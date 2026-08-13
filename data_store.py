# data_store.py
import json
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import date, datetime

from models import Player, Link, Event


class DataStore:
    def __init__(self) -> None:
        self.players: List[Player] = []
        self.links: List[Link] = []
        self.events: List[Event] = []

    def add_player(self, player: Player) -> None:
        if any(p.id == player.id for p in self.players):
            raise ValueError(f"Игрок с id={player.id} уже существует")
        self.players.append(player)

    def add_link(self, link: Link) -> None:
        source_exists = any(p.id == link.source_id for p in self.players)
        target_exists = any(p.id == link.target_id for p in self.players)
        if not (source_exists and target_exists):
            raise ValueError(
                f"Не удалось добавить связь: игроки {link.source_id}/{link.target_id} не найдены"
            )
        self.links.append(link)

    def add_event(self, event: Event) -> None:
        player_exists = any(p.id == event.player_id for p in self.players)
        if not player_exists:
            raise ValueError(
                f"Событие привязано к несуществующему игроку id={event.player_id}"
            )
        self.events.append(event)

    def delete_player(self, player_id: str) -> bool:
        player_found = any(p.id == player_id for p in self.players)
        if not player_found:
            return False
        
        self.players = [p for p in self.players if p.id != player_id]
        self.links = [
            l for l in self.links
            if l.source_id != player_id and l.target_id != player_id
        ]
        self.events = [e for e in self.events if e.player_id != player_id]
        return True

    def delete_link(self, link_id: str) -> bool:
        initial_length = len(self.links)
        self.links = [l for l in self.links if l.id != link_id]
        return len(self.links) < initial_length

    def delete_event(self, event_id: str) -> bool:
        initial_length = len(self.events)
        self.events = [e for e in self.events if e.id != event_id]
        return len(self.events) < initial_length

    def get_player_by_id(self, player_id: str) -> Optional[Player]:
        for p in self.players:
            if p.id == player_id:
                return p
        return None

    def get_link_by_id(self, link_id: str) -> Optional[Link]:
        for l in self.links:
            if l.id == link_id:
                return l
        return None

    def get_event_by_id(self, event_id: str) -> Optional[Event]:
        for e in self.events:
            if e.id == event_id:
                return e
        return None

    def search_by_name(self, query: str) -> List[Player]:
        q = query.lower()
        return [p for p in self.players if q in p.name.lower()]

    def get_stats(self) -> Dict[str, Any]:
        players_by_type = {}
        for p in self.players:
            players_by_type[p.type] = players_by_type.get(p.type, 0) + 1

        links_by_type = {}
        for l in self.links:
            links_by_type[l.type] = links_by_type.get(l.type, 0) + 1

        events_by_type = {}
        for e in self.events:
            events_by_type[e.type] = events_by_type.get(e.type, 0) + 1

        return {
            "total_players": len(self.players),
            "total_links": len(self.links),
            "total_events": len(self.events),
            "players_by_type": players_by_type,
            "links_by_type": links_by_type,
            "events_by_type": events_by_type,
        }

    def save_to_file(self, path: str) -> None:
        data = {
            "players": [p.to_dict() for p in self.players],
            "links": [l.to_dict() for l in self.links],
            "events": [e.to_dict() for e in self.events],
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    @classmethod
    def load_from_json(cls, path: str) -> "DataStore":
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        store = cls()
        
        for p_data in data.get("players", []):
            store.add_player(Player.from_dict(p_data))
        
        for l_data in data.get("links", []):
            try:
                store.add_link(Link.from_dict(l_data))
            except ValueError:
                pass
        
        for e_data in data.get("events", []):
            try:
                store.add_event(Event.from_dict(e_data))
            except ValueError:
                pass
        
        return store