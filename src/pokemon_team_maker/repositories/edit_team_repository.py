"""
SELECT a.id, a.name, a.description
FROM pokemon_abilities AS pa
JOIN abilities AS a ON pa.ability_id = a.id
WHERE pa.pokemon_id = ?;

SELECT m.id, m.name, m.type, m.power, m.stat_type, m.description
FROM pokemon_moves AS pm
JOIN moves AS m ON pm.move_id = m.id
WHERE pm.pokemon_id = ?;
"""

