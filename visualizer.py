# visualizer.py
import os

from pyvis.network import Network

from data_store import DataStore
from logger import setup_logger

logger = setup_logger("landscape_visualizer")

PLAYER_COLORS = {
    "company": "#3498db",
    "gov": "#e74c3c",
    "org": "#2ecc71",
    "person": "#f39c12",
    "consortium": "#9b59b6",
}

LINK_COLORS = {
    "ownership": "#1a5276",
    "partnership": "#16a085",
    "supply": "#27ae60",
    "competition": "#c0392b",
    "subsidiary": "#2980b9",
    "jv": "#8e44ad",
    "investment": "#f1c40f",
    "contract": "#e67e22",
    "other": "#95a5a6",
}


def build_graph_visualization(data_store: DataStore, layout: str = "force") -> str:
    logger.debug("Начало построения графа: layout=%s", layout)
    logger.debug("Игроков: %d, связей: %d", len(data_store.players), len(data_store.links))

    # БЕЛАЯ ТЕМА ДЛЯ ОТЛАДКИ
    net = Network(
        height="750px",
        width="100%",
        bgcolor="#ffffff",
        font_color="#000000",
        directed=True,
        notebook=False,
    )

    # Собираем ID узлов для быстрой проверки
    node_ids = set()

    # Добавляем узлы
    for player in data_store.players:
        player_id = str(player.id)
        node_ids.add(player_id)

        color = PLAYER_COLORS.get(player.type, "#95a5a6")

        size = 35
        if player.type == "consortium":
            size = 45
        elif player.type == "gov":
            size = 42
        elif player.type == "company":
            size = 38

        title_tooltip = f"<b>{player.name}</b><br>"
        title_tooltip += f"<b>Тип:</b> {player.type}<br>"
        if player.description:
            title_tooltip += f"<b>Описание:</b> {player.description}<br>"
        if player.hq:
            title_tooltip += f"<b>Штаб-квартира:</b> {player.hq}<br>"
        if player.website:
            title_tooltip += f'<b>Сайт:</b> <a href="{player.website}" style="color:#2980b9" target="_blank">{player.website}</a><br>'
        if player.founded_year:
            title_tooltip += f"<b>Год основания:</b> {player.founded_year}<br>"
        if player.employees is not None:
            title_tooltip += f"<b>Сотрудников:</b> {player.employees}<br>"
        if player.revenue is not None:
            title_tooltip += f"<b>Выручка:</b> {player.revenue:,.0f} ₽<br>"

        net.add_node(
            player_id,
            label=player.name,
            title=title_tooltip,
            color=color,
            size=size,
            shape="dot",
            font={"size": 18, "color": "#000000"},
        )

    logger.debug("Добавлено узлов: %d", len(node_ids))

    # Добавляем рёбра
    edges_added = 0
    edges_skipped = 0

    for link in data_store.links:
        source = str(link.source_id)
        target = str(link.target_id)

        # ПРОВЕРКА: ищем в множестве ID
        if source not in node_ids or target not in node_ids:
            logger.warning(
                "Связь пропущена: source_id=%s, target_id=%s (один из узлов отсутствует)",
                source,
                target,
            )
            edges_skipped += 1
            continue

        color = LINK_COLORS.get(link.type, "#95a5a6")
        strength_val = link.strength if link.strength is not None else 0.5
        width = max(2, 2 + strength_val * 6)

        title_tooltip = f"<b>Тип связи:</b> {link.type}<br>"
        title_tooltip += f"<b>Сила:</b> {strength_val:.2f}<br>"
        if link.description:
            title_tooltip += f"<b>Описание:</b> {link.description}<br>"
        if link.start_date:
            title_tooltip += f"<b>Начало:</b> {link.start_date}<br>"
        if link.end_date:
            title_tooltip += f"<b>Конец:</b> {link.end_date}<br>"

        net.add_edge(
            source=source,
            to=target,
            title=title_tooltip,
            color=color,
            arrows="to",
            label=f"{strength_val:.2f}",
            width=width,
            font={"size": 14, "color": "#000000", "strokeWidth": 2, "strokeColor": "#ffffff"},
        )
        edges_added += 1

    logger.info("Рёбер добавлено: %d, пропущено: %d", edges_added, edges_skipped)

    if layout == "hierarchical":
        net.set_options("""
        var options = {
          "physics": { "enabled": false },
          "layout": {
            "hierarchical": {
              "enabled": true,
              "direction": "UD",
              "sortMethod": "directed",
              "levelSeparation": 200,
              "nodeSpacing": 150
            }
          }
        }
        """)
    else:
        net.force_atlas_2based(
            gravity=-2000,
            central_gravity=0.01,
            spring_length=200,
            spring_strength=0.08,
            damping=0.4,
            overlap=0
        )

    output_path = "test_graph.html"
    net.save_graph(output_path)
    abs_path = os.path.abspath(output_path)

    logger.info("Граф сохранён: %s", abs_path)
    print(f"🌐 Граф сохранён: {abs_path}")

    return abs_path