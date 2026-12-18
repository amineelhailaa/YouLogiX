"""Business rules for parcels, their status and their tracking."""

from collections.abc import Sequence
from dataclasses import replace

from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError, NotFoundError
from app.core.service import BaseService
from app.modules.addresses.service import AddressService
from app.modules.auth.enums import UserRole
from app.modules.auth.models import User
from app.modules.clients.service import ClientService
from app.modules.couriers.service import CourierService
from app.modules.notifications.service import NotificationService
from app.modules.parcels.enums import ParcelStatus
from app.modules.parcels.models import Parcel, StatusHistory
from app.modules.parcels.repository import (
    ParcelFilters,
    ParcelRepository,
    ParcelSort,
    StatusHistoryRepository,
)
from app.modules.parcels.schemas import ParcelCreateByClient, ParcelUpdate
from app.modules.parcels.transitions import can_change_status
from app.modules.recipients.service import RecipientService
from app.modules.zones.service import ZoneService


class ParcelService(BaseService):
    """Operations on parcels. Every method that changes a parcel locks it first.

    Methods that take a user also check that they may see the parcel: a manager
    sees every parcel, a sender the ones they sent, a courier the ones assigned
    to them. Any other parcel gives 404, as if it did not exist.
    """

    def __init__(
        self,
        db: Session,
        client_service: ClientService,
        recipient_service: RecipientService,
        address_service: AddressService,
        zone_service: ZoneService,
        courier_service: CourierService,
        notification_service: NotificationService,
    ) -> None:
        super().__init__(db)
        self.parcels = ParcelRepository(db)
        self.history = StatusHistoryRepository(db)
        self.client_service = client_service
        self.recipient_service = recipient_service
        self.address_service = address_service
        self.zone_service = zone_service
        self.courier_service = courier_service
        self.notification_service = notification_service

    # Reading

    def get(self, parcel_id: int) -> Parcel:
        """Return the parcel, or raise NotFoundError."""
        parcel = self.parcels.get_by_id(parcel_id)
        if parcel is None:
            raise NotFoundError(f"Parcel {parcel_id} not found")
        return parcel

    def get_for_user(self, parcel_id: int, user: User) -> Parcel:
        """Return the parcel if the user may see it, or raise NotFoundError."""
        parcel = self.get(parcel_id)
        self._check_access(parcel, user)
        return parcel

    def list(
        self,
        offset: int,
        limit: int,
        filters: ParcelFilters = ParcelFilters(),
        sort_by: ParcelSort = ParcelSort.CREATED_AT,
        descending: bool = True,
    ) -> tuple[Sequence[Parcel], int]:
        """Return one page of parcels and how many match the filters."""
        parcels = self.parcels.list(offset, limit, filters, sort_by, descending)
        return parcels, self.parcels.count(filters)

    def list_for_user(
        self,
        user: User,
        offset: int,
        limit: int,
        filters: ParcelFilters = ParcelFilters(),
        sort_by: ParcelSort = ParcelSort.CREATED_AT,
        descending: bool = True,
    ) -> tuple[Sequence[Parcel], int]:
        """Same as list(), limited to the parcels the user may see."""
        if user.role == UserRole.SENDER:
            client = self.client_service.get_by_user_id(user.id)
            if client is None:
                return [], 0
            filters = replace(filters, client_id=client.id)
        elif user.role == UserRole.COURIER:
            courier = self.courier_service.get_by_user_id(user.id)
            if courier is None:
                return [], 0
            filters = replace(filters, courier_id=courier.id)
        return self.list(offset, limit, filters, sort_by, descending)

    def list_history(self, parcel_id: int, user: User) -> Sequence[StatusHistory]:
        """Return the status changes of the parcel, oldest first."""
        self.get_for_user(parcel_id, user)
        return self.history.list_by_parcel(parcel_id)

    def track(self, tracking_number: str) -> tuple[Parcel, str, Sequence[StatusHistory]]:
        """Return the parcel, its destination city and its history.

        This is public: send the result through to_parcel_tracking(), which hides
        the private data.
        """
        parcel = self.parcels.get_by_tracking_number(tracking_number)
        if parcel is None:
            raise NotFoundError(f"No parcel has the tracking number {tracking_number}")
        address = self.address_service.get_used_by_parcel(parcel.delivery_address_id)
        return parcel, address.city, self.history.list_by_parcel(parcel.id)

    # Changing

    def create(self, client_id: int, data: ParcelCreateByClient, actor_user_id: int) -> Parcel:
        """Create a parcel sent by the client. Its zone comes from the postal code.

        Raises:
            NotFoundError: The recipient or an address is not one of the client's.
            BusinessRuleError: An address has the wrong owner, or no active zone
                covers the delivery address.
        """
        self.recipient_service.get(client_id, data.recipient_id)
        pickup = self.address_service.get(client_id, data.pickup_address_id)
        if pickup.client_id != client_id:
            raise BusinessRuleError("The pickup address must belong to the client")
        zone_id = self._find_zone_id(client_id, data.recipient_id, data.delivery_address_id)

        # A manager's request also contains client_id, which is already a parameter.
        values = data.model_dump(exclude={"client_id"})
        parcel = self.parcels.add(Parcel(**values, client_id=client_id, zone_id=zone_id))
        self._add_history(parcel, actor_user_id)
        self.db.commit()
        return parcel

    def update(self, parcel_id: int, data: ParcelUpdate, user: User) -> Parcel:
        """Change only the fields that were sent.

        A new delivery address is only accepted before the parcel is collected.
        The zone is then calculated again, and the courier removed if it changed.
        """
        parcel = self._lock(parcel_id)
        self._check_access(parcel, user)
        if data.delivery_address_id is not None:
            if parcel.status != ParcelStatus.CREATED:
                raise BusinessRuleError(
                    "The delivery address cannot change once the parcel is collected"
                )
            zone_id = self._find_zone_id(
                parcel.client_id, parcel.recipient_id, data.delivery_address_id
            )
            self._set_zone(parcel, zone_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(parcel, field, value)
        self.db.commit()
        return parcel

    def change_zone(self, parcel_id: int, zone_id: int) -> Parcel:
        """Move the parcel to another active zone, for when its own is turned off.

        The courier is removed, because they may not cover the new zone.
        """
        parcel = self._lock(parcel_id)
        self._check_not_delivered(parcel)
        self.zone_service.get_active(zone_id)
        self._set_zone(parcel, zone_id)
        self.db.commit()
        return parcel

    def assign_courier(self, parcel_id: int, courier_id: int) -> Parcel:
        """Give the parcel to a courier, or replace the current one.

        Raises BusinessRuleError if the parcel is delivered, its zone is turned
        off, or the courier is turned off or does not cover the zone.
        """
        parcel = self._lock(parcel_id)
        self._check_not_delivered(parcel)
        self._check_zone_is_active(parcel)
        self.courier_service.check_can_deliver(courier_id, parcel.zone_id)
        parcel.courier_id = courier_id
        self.db.commit()
        return parcel

    def change_status(self, parcel_id: int, status: ParcelStatus, user: User) -> Parcel:
        """Move the parcel to the next status and notify the client.

        The status, its history and the notification are saved together.

        Raises BusinessRuleError if the zone is turned off, the status is not the
        next one, or the parcel has no courier.
        """
        parcel = self._lock(parcel_id)
        self._check_access(parcel, user)
        self._check_zone_is_active(parcel)
        if not can_change_status(parcel.status, status):
            raise BusinessRuleError(
                f"A parcel cannot go from {parcel.status.value} to {status.value}"
            )
        if parcel.courier_id is None:
            raise BusinessRuleError(f"Parcel {parcel_id} has no courier")
        parcel.status = status
        entry = self._add_history(parcel, user.id)
        self.notification_service.notify(entry.id)
        self.db.commit()
        return parcel

    def delete(self, parcel_id: int, user: User) -> None:
        """Hide a parcel that was not collected yet. Its history is kept."""
        parcel = self._lock(parcel_id)
        self._check_access(parcel, user)
        if parcel.status != ParcelStatus.CREATED:
            raise BusinessRuleError("A parcel cannot be deleted once it is collected")
        self.parcels.delete(parcel)
        self.db.commit()

    # Helpers

    def _lock(self, parcel_id: int) -> Parcel:
        """Return the parcel with the row locked, or raise NotFoundError."""
        parcel = self.parcels.get_for_update(parcel_id)
        if parcel is None:
            raise NotFoundError(f"Parcel {parcel_id} not found")
        return parcel

    def _check_access(self, parcel: Parcel, user: User) -> None:
        """Raise NotFoundError if the user may not see the parcel."""
        if user.role == UserRole.MANAGER:
            return
        if user.role == UserRole.SENDER:
            client = self.client_service.get_by_user_id(user.id)
            if client is not None and parcel.client_id == client.id:
                return
        if user.role == UserRole.COURIER:
            courier = self.courier_service.get_by_user_id(user.id)
            if courier is not None and parcel.courier_id == courier.id:
                return
        raise NotFoundError(f"Parcel {parcel.id} not found")

    def _find_zone_id(self, client_id: int, recipient_id: int, address_id: int) -> int:
        """Check the delivery address and return the active zone that covers it."""
        address = self.address_service.get(client_id, address_id)
        if address.recipient_id != recipient_id:
            raise BusinessRuleError("The delivery address must belong to the recipient")
        return self.zone_service.get_active_by_postal_code(address.postal_code).id

    def _add_history(self, parcel: Parcel, actor_user_id: int) -> StatusHistory:
        """Record the current status of the parcel and who set it."""
        return self.history.add(
            StatusHistory(
                parcel_id=parcel.id, status=parcel.status, actor_user_id=actor_user_id
            )
        )

    def _check_zone_is_active(self, parcel: Parcel) -> None:
        """Raise BusinessRuleError if the parcel is frozen by its zone."""
        if not self.zone_service.get(parcel.zone_id).is_active:
            raise BusinessRuleError(
                f"Zone {parcel.zone_id} is turned off: move the parcel to another zone first"
            )

    @staticmethod
    def _set_zone(parcel: Parcel, zone_id: int) -> None:
        """Change the zone and remove the courier, unless the zone is the same."""
        if parcel.zone_id != zone_id:
            parcel.zone_id = zone_id
            parcel.courier_id = None

    @staticmethod
    def _check_not_delivered(parcel: Parcel) -> None:
        """Raise BusinessRuleError if the parcel is already delivered."""
        if parcel.status == ParcelStatus.DELIVERED:
            raise BusinessRuleError(f"Parcel {parcel.id} is already delivered")
