# heuristics.py
import logging
from typing import List, Dict, Any

class HeuristicAgent:
    def __init__(self, store, logger: logging.Logger):
        self.store = store
        self.logger = logger
        self.logger.debug("HeuristicAgent инициализирован. Готов к анализу графа.")

    def suggest_links(self) -> List[Dict[str, Any]]:
        self.logger.debug("Запуск suggest_links: анализ графа...")
        suggestions = []
        players = self.store.players

        for i in range(len(players)):
            for j in range(i + 1, len(players)):
                p1 = players[i]
                p2 = players[j]

                score = 0.0
                reasons = []

                if p1.hq and p2.hq and p1.hq.lower() == p2.hq.lower():
                    score += 0.4
                    reasons.append("Одинаковый город штаб-квартиры")

                if p1.description and p2.description:
                    words1 = set(p1.description.lower().split())
                    words2 = set(p2.description.lower().split())
                    common = words1.intersection(words2)
                    if common:
                        bonus = min(0.3, len(common) * 0.1)
                        score += bonus
                        reasons.append(f"Общие темы: {', '.join(list(common)[:3])}")

                exists = False
                for link in self.store.links:
                    if (link.source_id == p1.id and link.target_id == p2.id) or \
                       (link.source_id == p2.id and link.target_id == p1.id):
                        exists = True
                        break
                if exists:
                    score -= 0.2
                    reasons.append("Связь уже существует (штраф)")

                if score > 0.1:
                    link_type = "partnership"
                    if p1.type == "company" and p2.type == "gov":
                        link_type = "contract"
                    elif p1.type == "gov" and p2.type == "company":
                        link_type = "investment"
                    elif p1.type == "company" and p2.type == "company":
                        link_type = "competition" if score < 0.3 else "partnership"

                    suggestions.append({
                        "source_id": p1.id,
                        "source_name": p1.name,
                        "target_id": p2.id,
                        "target_name": p2.name,
                        "type": link_type,
                        "strength": round(min(1.0, score + 0.2), 2),
                        "reason": ". ".join(reasons),
                        "score": round(score, 2)
                    })

        suggestions.sort(key=lambda x: x["score"], reverse=True)
        
        if suggestions:
            self.logger.info(f"Эвристики: найдено {len(suggestions)} предложений. Топ-3:")
            for s in suggestions[:3]:
                self.logger.debug(f"  - {s['source_name']} -> {s['target_name']} ({s['type']}), score={s['score']}")
        else:
            self.logger.info("Эвристики: предложений не найдено.")
            
        return suggestions[:3]

    def export_prompt(self) -> str:
        self.logger.debug("Формирование промта для LLM...")
        players_text = "\n".join([
            f"- ID {p.id}: {p.name} ({p.type}) — {p.description}"
            for p in self.store.players
        ])
        links_text = "\n".join([
            f"- {l.source_id} -> {l.target_id}: {l.type} (сила {l.strength})"
            for l in self.store.links
        ])

        prompt = f"""
### КОНТЕКСТ ДЛЯ LLM (АНАЛИЗ ЛАНДШАФТА)

Ты — аналитик рыночных связей. Проанализируй текущий ландшафт игроков.

**Игроки:**
{players_text}

**Существующие связи:**
{links_text}

**Задание для тебя (LLM):**
На основе описаний и типов игроков, предложи 3 новые стратегические связи, 
которые усилят ландшафт. Верни ответ в формате:
"Связь 1: [Игрок А] -> [Игрок Б] (Тип: ...), потому что ..."
"""
        return prompt