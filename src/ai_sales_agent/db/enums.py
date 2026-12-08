from enum import Enum


class Category(str, Enum):
    PHONE = "phone"
    LAPTOP = "laptop"
    TABLET = "tablet"
    ACCESSORY = "accessory"