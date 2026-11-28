from app.betting.domain.model.rarity import RarityLevel


class RarityIdentifier:
    def get_slot_result_rarity(self, result_type: str, emojis: list[str], rarities: dict[str, RarityLevel]) -> RarityLevel:
        if result_type == "jackpot":
            return rarities.get(emojis[0], RarityLevel.COMMON)

        rarity_priority = {
            RarityLevel.COMMON: 1,
            RarityLevel.UNCOMMON: 2,
            RarityLevel.RARE: 3,
            RarityLevel.EPIC: 4,
            RarityLevel.LEGENDARY: 5,
            RarityLevel.MYTHICAL: 6,
        }

        if result_type == "partial":
            repeated_emoji = max(set(emojis), key=emojis.count)
            unique_emoji = min(set(emojis), key=emojis.count)

            repeated_rarity = rarities.get(repeated_emoji, RarityLevel.COMMON)
            unique_rarity = rarities.get(unique_emoji, RarityLevel.COMMON)

            if rarity_priority[repeated_rarity] >= rarity_priority[unique_rarity]:
                return repeated_rarity
            return unique_rarity

        found = [rarities.get(emoji, RarityLevel.COMMON) for emoji in emojis]
        return max(found, key=lambda rarity: rarity_priority[rarity])
