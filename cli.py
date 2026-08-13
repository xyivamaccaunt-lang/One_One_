# cli.py
from datetime import date
import sys

from data_store import DataStore
from models import Player, Link, Event
from heuristics import HeuristicAgent
from logger import setup_logger
from player_config import PLAYERS_INIT_DATA, LINKS_INIT_DATA

logger = setup_logger("landscape_cli")


class CLI:
    """Простой консольный интерфейс для MVP Landscape."""

    def __init__(self, store: DataStore):
        self.store = store
        self.running = True
        self.heuristic_agent = HeuristicAgent(store, logger)

    @staticmethod
    def _print_player(p: Player) -> None:
        print(f"  ID: {p.id}")
        print(f"  Название: {p.name}")
        print(f"  Тип: {p.type}")
        if p.description:
            print(f"  Описание: {p.description}")
        if p.hq:
            print(f"  Штаб-квартира: {p.hq}")
        if p.website:
            print(f"  Сайт: {p.website}")
        if p.founded_year:
            print(f"  Год основания: {p.founded_year}")
        if p.employees is not None:
            print(f"  Кол-во сотрудников: {p.employees}")
        if p.revenue is not None:
            print(f"  Выручка: {p.revenue}")
        print()

    @staticmethod
    def _print_link(l: Link) -> None:
        print(f"  ID: {l.id}")
        print(f"  От: {l.source_id} -> К: {l.target_id}")
        print(f"  Тип: {l.type}")
        print(f"  Сила: {l.strength}")
        if l.description:
            print(f"  Описание: {l.description}")
        if l.start_date:
            print(f"  Начало: {l.start_date}")
        if l.end_date:
            print(f"  Конец: {l.end_date}")
        print()

    @staticmethod
    def _print_event(e: Event, player_name: str) -> None:
        print(f"  ID события: {e.id}")
        print(f"  Игрок: {player_name}")
        print(f"  Заголовок: {e.title}")
        print(f"  Тип: {e.type}")
        print(f"  Дата: {e.date}")
        if e.description:
            print(f"  Описание: {e.description}")
        print()

    def run(self) -> None:
        print("=== Landscape CLI (MVP, offline-first) ===")
        print(f"📊 Данные загружены: игроков={len(self.store.players)}, связей={len(self.store.links)}")
        print()
        print("Доступные команды: help, add_player, list_players, remove_player,")
        print("                  add_link, list_links, remove_link,")
        print("                  add_event, list_events, remove_event,")
        print("                  search <фраза>, stats, export <путь>, import <путь>,")
        print("                  suggest, reset, exit")
        print()

        while self.running:
            try:
                user_input = input("> ").strip()
                if not user_input:
                    continue

                parts = user_input.split(maxsplit=1)
                cmd = parts[0].lower()
                args = parts[1] if len(parts) > 1 else ""

                self._handle_command(cmd, args)
            except KeyboardInterrupt:
                print("\nПрервано пользователем.")
                break
            except Exception as e:
                logger.error("Ошибка в CLI: %s", e, exc_info=True)
                print(f"[Ошибка] {e}")

    def _handle_command(self, cmd: str, args: str) -> None:
        if cmd == "help":
            self._show_help()

        elif cmd == "reset":
            self._reset_to_demo()
            print("✅ Сброшено к демо-данным")
            print(f"📊 Игроков={len(self.store.players)}, связей={len(self.store.links)}")

        elif cmd == "add_player":
            parts = args.split(maxsplit=3)
            if len(parts) < 3:
                print("Формат: add_player <id> <name> <type> [описание]")
                print("  Типы: company, gov, org, person, consortium")
                return

            pid, name, ptype = parts[0], parts[1], parts[2]
            description = parts[3] if len(parts) > 3 else ""

            valid_types = ["company", "gov", "org", "person", "consortium"]
            if ptype not in valid_types:
                print(f"Неверный тип. Допустимые: {', '.join(valid_types)}")
                return

            player = Player(
                id=pid,
                name=name,
                type=ptype,
                description=description,
                hq=None,
                website=None,
                founded_year=None,
                employees=None,
                revenue=None,
            )
            try:
                self.store.add_player(player)
                print(f"Игрок '{name}' добавлен.")
                logger.info("Добавлен игрок: %s (%s)", name, pid)
            except ValueError as e:
                print(e)

        elif cmd == "list_players":
            if not self.store.players:
                print("Игроков нет.")
                return
            for p in self.store.players:
                self._print_player(p)

        elif cmd == "remove_player":
            pid = args.strip()
            if not pid:
                print("Формат: remove_player <id>")
                return
            removed = self.store.delete_player(pid)
            if removed:
                print(f"Игрок с ID '{pid}' и все связанные связи/события удалены.")
                logger.info("Удалён игрок: %s", pid)
            else:
                print(f"Игрок с ID '{pid}' не найден.")

        elif cmd == "add_link":
            parts = args.split(maxsplit=7)
            if len(parts) < 5:
                print("Формат: add_link <id> <source_id> <target_id> <type> <strength> [описание] [start_date] [end_date]")
                print("  Типы: ownership, partnership, supply, competition, subsidiary, jv, investment, contract, other")
                print("  Пример: add_link l1 p1 p2 contract 0.8 \"Госконтракт\" 2023-01-15 2025-12-31")
                return

            lid, src, tgt, ltype, strength_str = parts[0], parts[1], parts[2], parts[3], parts[4]
            desc = parts[5] if len(parts) > 5 else None
            start_date_str = parts[6] if len(parts) > 6 else None
            end_date_str = parts[7] if len(parts) > 7 else None

            valid_types = ["ownership", "partnership", "supply", "competition", 
                          "subsidiary", "jv", "investment", "contract", "other"]
            if ltype not in valid_types:
                print(f"Неверный тип связи. Допустимые: {', '.join(valid_types)}")
                return

            try:
                strength = float(strength_str)
                if not (0 <= strength <= 1):
                    print("Сила связи должна быть от 0 до 1")
                    return
            except ValueError:
                print("Сила связи должна быть числом")
                return

            start_date = None
            end_date = None
            if start_date_str:
                try:
                    start_date = date.fromisoformat(start_date_str)
                except ValueError:
                    print("Дата начала должна быть в формате YYYY-MM-DD")
                    return
            if end_date_str:
                try:
                    end_date = date.fromisoformat(end_date_str)
                except ValueError:
                    print("Дата окончания должна быть в формате YYYY-MM-DD")
                    return

            link = Link(
                id=lid,
                source_id=src,
                target_id=tgt,
                type=ltype,
                strength=strength,
                description=desc,
                start_date=start_date,
                end_date=end_date,
            )
            try:
                self.store.add_link(link)
                print(f"Связь '{lid}' добавлена.")
                logger.info("Добавлена связь: %s (%s -> %s)", lid, src, tgt)
            except ValueError as e:
                print(e)

        elif cmd == "list_links":
            if not self.store.links:
                print("Связей нет.")
                return
            for l in self.store.links:
                self._print_link(l)

        elif cmd == "remove_link":
            lid = args.strip()
            if not lid:
                print("Формат: remove_link <link_id>")
                return
            removed = self.store.delete_link(lid)
            if removed:
                print(f"Связь с ID '{lid}' удалена.")
                logger.info("Удалена связь: %s", lid)
            else:
                print(f"Связь с ID '{lid}' не найдена.")

        elif cmd == "add_event":
            parts = args.split(maxsplit=4)
            if len(parts) < 4:
                print("Формат: add_event <player_id> <title> <type> <YYYY-MM-DD> [описание]")
                print("  Типы: merger, acquisition, partnership, lawsuit, other")
                return

            pid, title, etype, date_str = parts[0], parts[1], parts[2], parts[3]
            desc = parts[4] if len(parts) > 4 else ""

            valid_types = ["merger", "acquisition", "partnership", "lawsuit", "other"]
            if etype not in valid_types:
                print(f"Неверный тип события. Допустимые: {', '.join(valid_types)}")
                return

            try:
                event_date = date.fromisoformat(date_str)
            except ValueError:
                print("Дата должна быть в формате YYYY-MM-DD")
                return

            next_num = max((int(e.id[1:]) for e in self.store.events if e.id.startswith("e")), default=0) + 1
            eid = f"e{next_num}"

            event = Event(id=eid, player_id=pid, title=title, description=desc, type=etype, date=event_date)
            try:
                self.store.add_event(event)
                print(f"Событие '{title}' добавлено.")
                logger.info("Добавлено событие: %s для игрока %s", title, pid)
            except ValueError as e:
                print(e)

        elif cmd == "list_events":
            if not self.store.events:
                print("Событий нет.")
                return
            for e in self.store.events:
                p = self.store.get_player_by_id(e.player_id)
                name = p.name if p else "[Игрок не найден]"
                self._print_event(e, name)

        elif cmd == "remove_event":
            eid = args.strip()
            if not eid:
                print("Формат: remove_event <event_id>")
                return
            removed = self.store.delete_event(eid)
            if removed:
                print(f"Событие с ID '{eid}' удалено.")
                logger.info("Удалено событие: %s", eid)
            else:
                print(f"Событие с ID '{eid}' не найдено.")

        elif cmd.startswith("search"):
            query = args.strip()
            if not query:
                print("Формат: search <фраза>")
                return
            results = self.store.search_by_name(query)
            if not results:
                print("Ничего не найдено.")
            else:
                for p in results:
                    self._print_player(p)

        elif cmd == "stats":
            stats = self.store.get_stats()
            print("=== Статистика ===")
            print(f"Игроков: {stats['total_players']}")
            print(f"Связей: {stats['total_links']}")
            print(f"Событий: {stats['total_events']}")

            print("По типам игроков:")
            for t, c in stats["players_by_type"].items():
                print(f"  {t}: {c}")

            print("По типам связей:")
            for t, c in stats["links_by_type"].items():
                print(f"  {t}: {c}")
            print()

        elif cmd.startswith("export"):
            path = args.strip()
            if not path:
                print("Формат: export <путь_к_файлу>")
                return
            try:
                self.store.save_to_file(path)
                print(f"Данные экспортированы в: {path}")
                logger.info("Экспорт данных в %s", path)
            except Exception as e:
                print(f"Ошибка экспорта: {e}")

        elif cmd.startswith("import"):
            path = args.strip()
            if not path:
                print("Формат: import <путь_к_файлу>")
                return
            try:
                new_store = DataStore.load_from_json(path)
                self.store.players = new_store.players
                self.store.links = new_store.links
                self.store.events = new_store.events
                print(f"Данные импортированы из: {path}")
                logger.info("Импорт данных из %s", path)
            except Exception as e:
                print(f"Ошибка импорта: {e}")

        elif cmd == "suggest":
            print("Анализ графа для предложения новых связей...")
            suggestions = self.heuristic_agent.suggest_links()
            if not suggestions:
                print("Предложений не найдено.")
            else:
                print("=== Предложения новых связей (ТОП-3) ===")
                for i, s in enumerate(suggestions, 1):
                    print(f"{i}. {s['source_name']} -> {s['target_name']}")
                    print(f"   Тип: {s['type']}, Сила: {s['strength']}")
                    print(f"   Причина: {s['reason']}")
                    print()

        elif cmd in ("exit", "quit"):
            self.running = False
            print("Выход из CLI.")

        else:
            print(f"Неизвестная команда: {cmd}. Введите 'help' для списка команд.")

    def _reset_to_demo(self) -> None:
        """Сбрасывает хранилище к демо-данным из player_config.py."""
        self.store.players = []
        self.store.links = []
        self.store.events = []

        player_ids = set()
        for p_data in PLAYERS_INIT_DATA:
            player = Player.from_dict(p_data)
            self.store.add_player(player)
            player_ids.add(player.id)

        for l_data in LINKS_INIT_DATA:
            link = Link.from_dict(l_data)
            try:
                self.store.add_link(link)
            except ValueError:
                pass

    def _show_help(self) -> None:
        help_text = """
Доступные команды:
  help                 — показать эту справку
  reset                — сбросить к демо-данным из player_config.py
  
  add_player <id> <name> <type> [описание] — добавить игрока
  list_players         — вывести всех игроков
  remove_player <id>   — удалить игрока (каскадно)
  
  add_link <id> <src> <tgt> <type> <strength> [описание] [start] [end] — добавить связь
  list_links           — вывести все связи
  remove_link <id>     — удалить связь
  
  add_event <pid> <title> <type> <YYYY-MM-DD> [описание] — добавить событие
  list_events          — вывести все события
  remove_event <eid>   — удалить событие
  
  search <фраза>       — поиск игрока по названию
  stats                — статистика по сущностям
  export <путь>        — выгрузить данные в JSON
  import <путь>        — загрузить данные из JSON
  suggest              — предложить новые связи (эвристики)
  exit / quit          — выход из CLI
"""
        print(help_text)


def load_demo_data() -> DataStore:
    """Загружает демо-данные из player_config.py."""
    store = DataStore()
    
    player_ids = set()
    for p_data in PLAYERS_INIT_DATA:
        player = Player.from_dict(p_data)
        store.add_player(player)
        player_ids.add(player.id)

    for l_data in LINKS_INIT_DATA:
        link = Link.from_dict(l_data)
        try:
            store.add_link(link)
        except ValueError:
            pass

    return store


def main() -> None:
    store = load_demo_data()
    print(f"📂 Загружены демо-данные из player_config.py: игроков={len(store.players)}, связей={len(store.links)}")
    cli = CLI(store)
    cli.run()


if __name__ == "__main__":
    main()