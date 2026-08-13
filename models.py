from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any
from datetime import date

@dataclass
class Player:
    id: str
    name: str
    type: str
    description: Optional[str] = None
    hq: Optional[str] = None
    website: Optional[str] = None
    founded_year: Optional[int] = None
    employees: Optional[int] = None
    revenue: Optional[float] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Player":
        return cls(
            id=str(data["id"]),
            name=data["name"],
            type=data["type"],
            description=data.get("description"),
            hq=data.get("hq"),
            website=data.get("website"),
            founded_year=data.get("founded_year"),
            employees=data.get("employees"),
            revenue=data.get("revenue"),
        )

@dataclass
class Link:
    id: str
    source_id: str
    target_id: str
    type: str
    strength: float
    description: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        if data["start_date"]:
            data["start_date"] = data["start_date"].isoformat()
        if data["end_date"]:
            data["end_date"] = data["end_date"].isoformat()
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Link":
        from datetime import datetime
        
        def parse_date(d):
            if isinstance(d, str) and d:
                return datetime.strptime(d, "%Y-%m-%d").date()
            return d
            
        return cls(
            id=str(data["id"]),
            source_id=str(data["source_id"]),
            target_id=str(data["target_id"]),
            type=data["type"],
            strength=float(data["strength"]),
            description=data.get("description"),
            start_date=parse_date(data.get("start_date")),
            end_date=parse_date(data.get("end_date")),
        )

@dataclass
class Event:
    id: str
    player_id: str
    title: str
    type: str
    date: date
    description: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["date"] = data["date"].isoformat()
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Event":
        from datetime import datetime
        return cls(
            id=str(data["id"]),
            player_id=str(data["player_id"]),
            title=data["title"],
            type=data["type"],
            date=datetime.strptime(data["date"], "%Y-%m-%d").date(),
            description=data.get("description"),
        )
