from dataclasses import dataclass


@dataclass
class Engineer:
    name: str = "Abdelrahman Abubakr"
    position: str = "Computer Vision Team Lead"
    company: str = "avatarin"
    location: str = "Tokyo, Japan"


me = Engineer()
