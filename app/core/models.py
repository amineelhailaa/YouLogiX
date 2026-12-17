"""Registry of all ORM models.

Alembic only sees models that are imported here. Add one import per new model:
a missing import can make autogenerate produce a migration that drops its table.

app/main.py imports this file too: a foreign key only works if the model of the
table it points to is loaded.
"""

from app.modules.addresses.models import Address
from app.modules.auth.models import User
from app.modules.clients.models import Client
from app.modules.couriers.models import Courier, CourierZone
from app.modules.notifications.models import Notification
from app.modules.parcels.models import Parcel, StatusHistory
from app.modules.recipients.models import Recipient
from app.modules.zones.models import Zone, ZonePostalCode

__all__ = [
    "Address",
    "Client",
    "Courier",
    "CourierZone",
    "Notification",
    "Parcel",
    "Recipient",
    "StatusHistory",
    "User",
    "Zone",
    "ZonePostalCode",
]
