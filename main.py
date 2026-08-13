# main.py
from data_store import DataStore
from player_config import PLAYERS_INIT_DATA, LINKS_INIT_DATA
from visualizer import build_graph_visualization
from models import Player, Link
from logger import setup_logger

logger = setup_logger("landscape_main")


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


def main():
    print("🎨 Landscape Graph — визуализация")
    print("📂 Загрузка демо-данных из player_config.py...")
    
    store = load_demo_data()
    print(f"✅ Загружено: игроков={len(store.players)}, связей={len(store.links)}")
    
    print("🎨 Строим граф визуализации...")
    html_file = build_graph_visualization(store, layout="force")
    print(f"🎉 Готово! Граф сохранён в: {html_file}")
    print("🌐 Открывается в браузере...")


if __name__ == "__main__":
    main()