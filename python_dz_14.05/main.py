from abc import ABC, abstractmethod
import random

class EventLogger:
    def __init__(self):
        self._logs = []

    def log(self, message: str):
        self._logs.append(message)
        print(f"[ПОДІЯ] {message}")

    def show_logs(self):
        print("\n--- Журнал подій ---")
        for log in self._logs[-20:]:
            print(f"> {log}")
        print("--------------------\n")

logger = EventLogger()

class Item(ABC):
    def __init__(self, name: str, price: int):
        self._name = name
        self._price = price

    @property
    def name(self): return self._name
    
    @property
    def price(self): return self._price

    @abstractmethod
    def apply(self, hero):
        pass

class Weapon(Item):
    def __init__(self, name: str, price: int, damage_bonus: int):
        super().__init__(name, price)
        self.damage_bonus = damage_bonus

    def apply(self, hero):
        hero.weapon = self
        logger.log(f"{hero.name} екіпірував зброю: {self.name} (+{self.damage_bonus} до шкоди).")

class Armor(Item):
    def __init__(self, name: str, price: int, defense_bonus: int):
        super().__init__(name, price)
        self.defense_bonus = defense_bonus

    def apply(self, hero):
        hero.armor = self
        logger.log(f"{hero.name} екіпірував броню: {self.name} (-{self.defense_bonus} отримуваної шкоди).")

class Potion(Item):
    def __init__(self, name: str, price: int, heal_amount: int):
        super().__init__(name, price)
        self.heal_amount = heal_amount

    def apply(self, hero):
        hero.heal(self.heal_amount)
        logger.log(f"{hero.name} випив {self.name} і відновив {self.heal_amount} ЗД.")

class Entity(ABC):
    def __init__(self, name: str, max_hp: int, damage: int):
        self._name = name
        self._max_hp = max_hp
        self._hp = max_hp
        self._base_damage = damage
        self._is_alive = True

    @property
    def name(self): return self._name

    @property
    def hp(self): return self._hp

    @property
    def max_hp(self): return self._max_hp

    @property
    def is_alive(self): return self._is_alive

    def heal(self, amount: int):
        if not self._is_alive:
            return
        self._hp = min(self._max_hp, self._hp + amount)

    @abstractmethod
    def attack(self, target):
        pass

    @abstractmethod
    def take_damage(self, amount: int):
        pass

class Monster(Entity):
    def __init__(self, name: str, max_hp: int, damage: int, gold_reward: int, xp_reward: int):
        super().__init__(name, max_hp, damage)
        self._gold_reward = gold_reward
        self._xp_reward = xp_reward

    @property
    def gold_reward(self): return self._gold_reward
    
    @property
    def xp_reward(self): return self._xp_reward

    def attack(self, target):
        logger.log(f"Монстр {self.name} атакує {target.name} на {self._base_damage} шкоди!")
        target.take_damage(self._base_damage)

    def take_damage(self, amount: int):
        self._hp -= amount
        if self._hp <= 0:
            self._hp = 0
            self._is_alive = False
            logger.log(f"Монстр {self.name} гине!")
        else:
            logger.log(f"Монстр {self.name} отримує {amount} шкоди. Залишилось ЗД: {self._hp}/{self._max_hp}")

class Goblin(Monster):
    def __init__(self): super().__init__("Гоблін", 30, 5, 10, 15)

class Orc(Monster):
    def __init__(self): super().__init__("Орк", 60, 12, 25, 30)

class Skeleton(Monster):
    def __init__(self): super().__init__("Скелет", 40, 8, 15, 20)
    
    def take_damage(self, amount: int):
        reduced = max(1, amount - 3)
        logger.log(f"{self.name} має опір до атак! Шкоду знижено з {amount} до {reduced}.")
        super().take_damage(reduced)

class Troll(Monster):
    def __init__(self): super().__init__("Троль", 80, 10, 40, 50)
    
    def attack(self, target):
        super().attack(target)
        self.heal(5)
        logger.log(f"{self.name} регенерує 5 ЗД! (Поточне ЗД: {self._hp})")

class Dragon(Monster):
    def __init__(self): super().__init__("Дракон", 150, 25, 100, 150)
    
    def attack(self, target):
        if random.random() > 0.7:
            logger.log(f"{self.name} ДИХАЄ ВОГНЕМ! Критична шкода!")
            target.take_damage(self._base_damage * 2)
        else:
            super().attack(target)

class Hero(Entity):
    def __init__(self, name: str, max_hp: int, damage: int):
        super().__init__(name, max_hp, damage)
        self._level = 1
        self._xp = 0
        self._gold = 50
        self.weapon = None
        self.armor = None

    @property
    def level(self): return self._level
    
    @property
    def xp(self): return self._xp
    
    @property
    def gold(self): return self._gold

    def spend_gold(self, amount: int) -> bool:
        if self._gold >= amount:
            self._gold -= amount
            return True
        return False

    def gain_gold(self, amount: int):
        self._gold += amount

    def gain_xp(self, amount: int):
        self._xp += amount
        logger.log(f"{self.name} отримує {amount} досвіду.")
        if self._xp >= self._level * 100:
            self._level_up()

    def _level_up(self):
        self._level += 1
        self._xp = 0
        self._max_hp += 10
        self._base_damage += 2
        self.heal(self._max_hp)
        logger.log(f"РІВЕНЬ ПІДВИЩЕНО! {self.name} досяг рівня {self._level}!")

    def get_total_damage(self):
        return self._base_damage + (self.weapon.damage_bonus if self.weapon else 0)

    def get_total_defense(self):
        return self.armor.defense_bonus if self.armor else 0

    def attack(self, target):
        dmg = self.get_total_damage()
        logger.log(f"Герой {self.name} атакує {target.name} на {dmg} шкоди.")
        target.take_damage(dmg)

    def take_damage(self, amount: int):
        defense = self.get_total_defense()
        actual_damage = max(1, amount - defense)
        if defense > 0:
            logger.log(f"Броня поглинає {min(amount, defense)} шкоди!")
        
        self._hp -= actual_damage
        if self._hp <= 0:
            self._hp = 0
            self._is_alive = False
            logger.log(f"Герой {self.name} ПАВ У БОЮ!")
        else:
            logger.log(f"Герой {self.name} отримує {actual_damage} шкоди. Залишилось ЗД: {self._hp}/{self._max_hp}")

    @abstractmethod
    def special_ability(self, target):
        pass

class Warrior(Hero):
    def __init__(self, name): super().__init__(name, 100, 10)
    
    def special_ability(self, target):
        logger.log(f"{self.name} використовує 'Потужний удар'!")
        target.take_damage(self.get_total_damage() + 10)

class Mage(Hero):
    def __init__(self, name): super().__init__(name, 60, 15)
    
    def special_ability(self, target):
        logger.log(f"{self.name} читає заклинання 'Вогняна куля'!")
        target.take_damage(self.get_total_damage() * 2)

class Archer(Hero):
    def __init__(self, name): super().__init__(name, 80, 12)
    
    def special_ability(self, target):
        logger.log(f"{self.name} випускає 'Подвійну стрілу'!")
        self.attack(target)
        self.attack(target)

    def take_damage(self, amount: int):
        if random.random() < 0.25:
            logger.log(f"{self.name} ухиляється від атаки!")
        else:
            super().take_damage(amount)

class Healer(Hero):
    def __init__(self, name): super().__init__(name, 70, 8)
    
    def special_ability(self, target):
        heal_val = 20 + self.level * 5
        logger.log(f"{self.name} використовує 'Зцілення' на себе!")
        self.heal(heal_val)

class Assassin(Hero):
    def __init__(self, name): super().__init__(name, 70, 14)
    
    def special_ability(self, target):
        logger.log(f"{self.name} завдає удару в спину!")
        target.take_damage(self.get_total_damage() * 3)

class HeroFactory:
    _heroes = {"воїн": Warrior, "маг": Mage, "лучник": Archer, "лікар": Healer, "асасин": Assassin}
    
    @staticmethod
    def create(hero_type: str, name: str) -> Hero:
        hero_class = HeroFactory._heroes.get(hero_type.lower())
        if hero_class: return hero_class(name)
        raise ValueError(f"Невідомий клас героя: {hero_type}")

class MonsterFactory:
    _monsters = {"гоблін": Goblin, "орк": Orc, "скелет": Skeleton, "троль": Troll, "дракон": Dragon}
    
    @staticmethod
    def create(monster_type: str) -> Monster:
        monster_class = MonsterFactory._monsters.get(monster_type.lower())
        if monster_class: return monster_class()
        raise ValueError(f"Невідомий клас монстра: {monster_type}")

class Quest:
    def __init__(self, name: str, difficulty_multiplier: float, possible_monsters: list, reward: int):
        self.name = name
        self.difficulty = difficulty_multiplier
        self.possible_monsters = possible_monsters
        self.reward = reward
        self.completed = False

    def get_random_monster(self) -> Monster:
        m_type = random.choice(self.possible_monsters)
        monster = MonsterFactory.create(m_type)
        monster._max_hp = int(monster.max_hp * self.difficulty)
        monster._hp = monster._max_hp
        monster._base_damage = int(monster._base_damage * self.difficulty)
        return monster

class CombatManager:
    @staticmethod
    def fight(hero: Hero, monster: Monster):
        logger.log(f"Починається бій! {hero.name} (Рівень {hero.level}) проти {monster.name} ({monster.hp} ЗД)")
        
        while hero.is_alive and monster.is_alive:
            if random.random() < 0.3:
                hero.special_ability(monster)
            else:
                hero.attack(monster)
            
            if not monster.is_alive:
                break
            
            monster.attack(hero)

        if hero.is_alive:
            logger.log(f"Перемога! {hero.name} здолав {monster.name}.")
            hero.gain_gold(monster.gold_reward)
            hero.gain_xp(monster.xp_reward)
            return True
        else:
            logger.log(f"Поразка... {hero.name} був переможений.")
            return False

class GuildApp:
    def __init__(self):
        self.heroes = []
        self.shop_items = [
            Weapon("Дерев'яний меч", 20, 5), 
            Weapon("Сталевий меч", 100, 15), 
            Weapon("Магічний посох", 150, 25),
            Armor("Шкіряна куртка", 30, 3), 
            Armor("Кольчуга", 120, 8), 
            Armor("Латний обладунок", 250, 15),
            Potion("Мале зілля", 15, 30), 
            Potion("Велике зілля", 40, 100)
        ]
        self.quests = [
            Quest("Полювання на щурів", 1.0, ["гоблін", "скелет"], 20),
            Quest("Захист села", 1.2, ["орк", "гоблін"], 50),
            Quest("Очищення кладовища", 1.5, ["скелет"], 75),
            Quest("Печера Троля", 2.0, ["троль"], 150),
            Quest("Вбити Дракона", 3.5, ["дракон"], 500)
        ]

    def print_menu(self):
        print("\n" + "="*45)
        print("ГІЛЬДІЯ МИСЛИВЦІВ НА МОНСТРІВ")
        print("="*45)
        print("1. Створити героя")
        print("2. Показати героїв")
        print("3. Показати магазин")
        print("4. Купити предмет")
        print("5. Показати завдання")
        print("6. Відправити героя на завдання")
        print("7. Почати тренувальний бій")
        print("8. Відпочинок (відновити здоров'я героїв)")
        print("9. Показати журнал подій")
        print("0. Вийти з гри")
        print("="*45)

    def create_hero(self):
        name = input("Ім'я героя: ")
        print("Доступні класи: Воїн, Маг, Лучник, Лікар, Асасин")
        h_type = input("Клас героя: ")
        try:
            hero = HeroFactory.create(h_type, name)
            self.heroes.append(hero)
            logger.log(f"До гільдії приєднався новий герой: {name} ({h_type.capitalize()})")
        except ValueError as e:
            print("Помилка: Невідомий клас героя.")

    def show_heroes(self):
        if not self.heroes:
            print("У гільдії поки немає героїв.")
            return
        
        filter_name = input("Введіть ім'я для пошуку (або натисніть Enter для всіх): ").strip().lower()
        
        sorted_heroes = sorted(self.heroes, key=lambda h: (h.level, h.gold), reverse=True)
        
        print("\n{:<15} | {:<10} | {:<5} | {:<8} | {:<10} | {:<10}".format("Ім'я", "Статус", "Рів.", "Золото", "ЗД", "Шкода/Броня"))
        print("-" * 75)
        for h in sorted_heroes:
            if filter_name and filter_name not in h.name.lower():
                continue
            status = "Живий" if h.is_alive else "МЕРТВИЙ"
            w_dmg = f"+{h.weapon.damage_bonus}" if h.weapon else "+0"
            a_def = f"+{h.armor.defense_bonus}" if h.armor else "+0"
            print(f"{h.name:<15} | {status:<10} | {h.level:<5} | {h.gold:<8} | {h.hp}/{h.max_hp:<6} | {h.get_total_damage()} ({w_dmg}) / {a_def}")

    def show_shop(self):
        print("\nмагаз")
        for i, item in enumerate(self.shop_items):
            desc = ""
            if isinstance(item, Weapon): desc = f"+{item.damage_bonus} Шкода"
            elif isinstance(item, Armor): desc = f"+{item.defense_bonus} Захист"
            elif isinstance(item, Potion): desc = f"+{item.heal_amount} Відн. ЗД"
            print(f"{i+1}. {item.name:<18} | Ціна: {item.price:<4} | Ефект: {desc}")

    def buy_item(self):
        if not self.heroes:
            print("Немає героїв для покупок.")
            return
            
        self.show_shop()
        try:
            h_idx = int(input("\nВиберіть номер героя (по порядку додавання, починаючи з 1): ")) - 1
            hero = self.heroes[h_idx]
            
            if not hero.is_alive:
                print("Мертві герої не ходять по магазинах!")
                return
                
            i_idx = int(input("Номер предмета для покупки: ")) - 1
            item = self.shop_items[i_idx]
            
            if hero.spend_gold(item.price):
                item.apply(hero)
            else:
                print(f"Недостатньо золота у {hero.name}! Потрібно {item.price}, є {hero.gold}.")
        except (ValueError, IndexError):
            print("Невірне введення!")

    def show_quests(self):
        print("\n--- ДОСТУПНІ ЗАВДАННЯ ---")
        for i, q in enumerate(self.quests):
            status = "[Виконано]" if q.completed else "[Доступно]"
            print(f"{i+1}. {q.name:<20} | Складність: x{q.difficulty:<3} | Нагорода: {q.reward:<4} | {status}")

    def send_to_quest(self):
        if not self.heroes:
            print("Немає героїв для виконання завдань.")
            return

        self.show_quests()
        try:
            q_idx = int(input("\nНомер завдання: ")) - 1
            quest = self.quests[q_idx]
            
            if quest.completed:
                print("Це завдання вже виконано!")
                return

            h_idx = int(input("Номер героя (починаючи з 1): ")) - 1
            hero = self.heroes[h_idx]
            
            if not hero.is_alive:
                print(f"Неможливо відправити мертвого героя на завдання!")
                return

            monster = quest.get_random_monster()
            success = CombatManager.fight(hero, monster)
            
            if success:
                hero.gain_gold(quest.reward)
                quest.completed = True
        except (ValueError, IndexError):
            print("Невірне введення!")

    def training_fight(self):
        if not self.heroes:
            print("Немає героїв для тренування.")
            return
            
        print("\n--- ТРЕНУВАЛЬНИЙ БІЙ ---")
        try:
            h_idx = int(input("Номер героя (починаючи з 1): ")) - 1
            hero = self.heroes[h_idx]
            
            if not hero.is_alive:
                print("Мертві герої не тренуються.")
                return
                
            types = list(MonsterFactory._monsters.keys())
            print("Доступні монстри для тренування:", ", ".join(types))
            m_type = input("Оберіть монстра: ")
            
            monster = MonsterFactory.create(m_type)
            CombatManager.fight(hero, monster)
        except (ValueError, IndexError):
            print("невірне введення!")

    def rest_heroes(self):
        price = 10
        print(f"\nвідпочинок відновлює здоров'я. Ціна: {price} золота з кожного героя.")
        for h in self.heroes:
            if h.gold >= price:
                h.spend_gold(price)
                if not h.is_alive:
                    h._is_alive = True
                    logger.log(f"{h.name} був воскрешений у храмі!")
                h.heal(h.max_hp)
                logger.log(f"{h.name} повністю відновив сили.")
            else:
                print(f"У {h.name} недостатньо золота для відпочинку!")

    def run(self):
        while True:
            self.print_menu()
            choice = input("ваш вибір: ")
            if choice == "1": self.create_hero()
            elif choice == "2": self.show_heroes()
            elif choice == "3": self.show_shop()
            elif choice == "4": self.buy_item()
            elif choice == "5": self.show_quests()
            elif choice == "6": self.send_to_quest()
            elif choice == "7": self.training_fight()
            elif choice == "8": self.rest_heroes()
            elif choice == "9": logger.show_logs()
            elif choice == "0":
                print("вихід з гри.")
                break
            else:
                print("невідома команда.")

if __name__ == "__main__":
    app = GuildApp()
    app.run()