"""Business rules for couriers and the zones they cover."""

from collections.abc import Sequence

from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError, ConflictError, NotFoundError
from app.core.service import BaseService
from app.modules.auth.enums import UserRole
from app.modules.auth.service import AuthService
from app.modules.couriers.models import Courier, CourierZone
from app.modules.couriers.repository import CourierRepository, CourierZoneRepository
from app.modules.couriers.schemas import CourierCreate, CourierUpdate
from app.modules.zones.service import ZoneService


class CourierService(BaseService):
    """Operations on couriers. Owns the transaction: only services commit."""

    def __init__(
        self, db: Session, zone_service: ZoneService, auth_service: AuthService
    ) -> None:
        super().__init__(db)
        self.couriers = CourierRepository(db)
        self.courier_zones = CourierZoneRepository(db)
        self.zone_service = zone_service
        self.auth_service = auth_service

    def get(self, courier_id: int) -> Courier:
        """Return the courier, active or not, or raise NotFoundError."""
        courier = self.couriers.get_by_id(courier_id)
        if courier is None:
            raise NotFoundError(f"Courier {courier_id} not found")
        return courier

    def get_by_user_id(self, user_id: int) -> Courier | None:
        """Return the courier linked to this account, or None."""
        return self.couriers.get_by_user_id(user_id)

    def list(self, offset: int, limit: int) -> tuple[Sequence[Courier], int]:
        """Return one page of couriers and the total number of couriers."""
        return self.couriers.list(offset, limit), self.couriers.count()

    def list_by_zone(self, zone_id: int) -> Sequence[Courier]:
        """Return the active couriers who can deliver in the zone.

        Helps the manager choose who to assign a parcel to. Raises NotFoundError if
        the zone does not exist.
        """
        self.zone_service.get(zone_id)
        return self.couriers.list_by_zone(zone_id)

    def create(self, data: CourierCreate) -> Courier:
        """Create a courier without an account or a zone.

        Raises ConflictError if the phone number is already used.
        """
        self._check_phone_is_free(data.phone)
        courier = Courier(**data.model_dump())
        self.db.add(courier)
        self._commit("A courier with this phone number already exists")
        return courier

    def update(self, courier_id: int, data: CourierUpdate) -> Courier:
        """Change only the fields that were sent.

        Raises ConflictError if the new phone number belongs to another courier.
        """
        courier = self.get(courier_id)
        self._check_phone_is_free(data.phone, ignored_courier_id=courier.id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(courier, field, value)
        self._commit("A courier with this phone number already exists")
        return courier

    def turn_off(self, courier_id: int) -> None:
        """Turn off a courier who no longer works. Their zones and history are kept.

        Their account is blocked at the same time, so they can no longer log in.

        Raises BusinessRuleError if they still have undelivered parcels.
        """
        courier = self._lock(courier_id)
        if self.couriers.has_undelivered_parcels(courier_id):
            raise BusinessRuleError(f"Courier {courier_id} still has undelivered parcels")
        self.couriers.delete(courier)
        if courier.user_id is not None:
            self.auth_service.set_active(courier.user_id, False)
        self.db.commit()

    def turn_on(self, courier_id: int) -> Courier:
        """Turn a courier back on, with the zones they covered before.

        Their account is unblocked at the same time.
        """
        courier = self._lock(courier_id)
        courier.is_active = True
        if courier.user_id is not None:
            self.auth_service.set_active(courier.user_id, True)
        self.db.commit()
        return courier

    def create_account(self, courier_id: int, email: str, password: str) -> Courier:
        """Create the courier's login. The role is always COURIER.

        The account and its link to the courier are saved together.

        Raises:
            NotFoundError: The courier does not exist.
            ConflictError: They already have an account, or the email is used.
        """
        courier = self._lock(courier_id)
        if courier.user_id is not None:
            raise ConflictError(f"Courier {courier_id} already has an account")
        user = self.auth_service.add_user(email, password, UserRole.COURIER)
        user.is_active = courier.is_active
        courier.user_id = user.id
        self.db.commit()
        return courier

    def list_zones(self, courier_id: int) -> Sequence[CourierZone]:
        """Return the zones the courier currently covers."""
        self.get(courier_id)
        return self.courier_zones.list_by_courier(courier_id)

    def add_zone(self, courier_id: int, zone_id: int) -> CourierZone:
        """Let the courier deliver in a zone.

        If they covered it before, the old link is turned back on.

        Raises:
            NotFoundError: The courier or the zone does not exist.
            BusinessRuleError: The courier or the zone is turned off.
            ConflictError: The courier already covers the zone.
        """
        if not self.get(courier_id).is_active:
            raise BusinessRuleError(f"Courier {courier_id} is turned off")
        self.zone_service.get_active(zone_id)

        already_covered = f"Courier {courier_id} already covers zone {zone_id}"
        link = self.courier_zones.get_by_pair(courier_id, zone_id)
        if link is None:
            link = CourierZone(courier_id=courier_id, zone_id=zone_id)
            self.db.add(link)
        elif link.is_active:
            raise ConflictError(already_covered)
        else:
            link.is_active = True

        self._commit(already_covered)
        return link

    def remove_zone(self, courier_id: int, zone_id: int) -> None:
        """Stop the courier from delivering in a zone. The link is only turned off.

        Raises:
            NotFoundError: The courier does not exist or does not cover the zone.
            BusinessRuleError: They still have undelivered parcels there.
        """
        self._lock(courier_id)
        link = self.courier_zones.get_by_pair(courier_id, zone_id)
        if link is None or not link.is_active:
            raise NotFoundError(f"Courier {courier_id} does not cover zone {zone_id}")
        if self.couriers.has_undelivered_parcels(courier_id, zone_id):
            raise BusinessRuleError(
                f"Courier {courier_id} still has undelivered parcels in zone {zone_id}"
            )
        self.courier_zones.delete(link)
        self.db.commit()

    def check_can_deliver(self, courier_id: int, zone_id: int) -> None:
        """Check that a parcel of the zone can be assigned to the courier.

        Locks the courier until the caller commits, so nobody can turn them off or
        remove the zone between this check and the assignment.

        Raises:
            NotFoundError: The courier does not exist.
            BusinessRuleError: They are turned off or do not cover the zone.
        """
        if not self._lock(courier_id).is_active:
            raise BusinessRuleError(f"Courier {courier_id} is turned off")
        link = self.courier_zones.get_by_pair(courier_id, zone_id)
        if link is None or not link.is_active:
            raise BusinessRuleError(f"Courier {courier_id} does not cover zone {zone_id}")

    def _lock(self, courier_id: int) -> Courier:
        """Return the courier with the row locked, or raise NotFoundError."""
        courier = self.couriers.get_for_update(courier_id)
        if courier is None:
            raise NotFoundError(f"Courier {courier_id} not found")
        return courier

    def _check_phone_is_free(
        self, phone: str | None, ignored_courier_id: int | None = None
    ) -> None:
        """Raise ConflictError if another courier already uses this number."""
        if phone is None:
            return
        existing = self.couriers.get_by_phone(phone)
        if existing is not None and existing.id != ignored_courier_id:
            raise ConflictError(f"A courier with the phone number {phone} already exists")
