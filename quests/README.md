# Industry · 479 квестів і 22 розділи

Версія для GTNH 2.9.0-RC-1. До 416 попередніх квестів додано 63. З них 15 старих завдань розміщуються в розділах GTNH. Додано робочі завдання для одноблочних машин та окремі розділи IV–UIV. Базова мова англійська.

Для оновлення вже встановленої версії GTIR збережіть копії світу, config/betterquesting та JAR і зупиніть гру. Розпакуйте архів. У PowerShell з каталогу патча виконайте `python upgrade.py "C:\path\to\GTNH\.minecraft" "Final UPGRADE"`. Якщо звіт правильний, повторіть команду з `--apply`. Оновлюються DefaultQuests та QuestDatabase.json указаного світу. Каталог QuestProgress не змінюється. Інші світи потрібно перевіряти окремо. Для початкового встановлення на стандартну книгу використовуйте patch.py за інструкцією нижче.

---

## Попередні етапи

# Оновлення RC1 · 416 завдань

Папка розширення містить оновлений патч. Для свіжої бази використовуйте patch.py з окремою текою призначення. Для вже встановлених 382 завдань GTIR у стандартному RC1 закрийте Minecraft і зробіть копію config/betterquesting та saves. Запустіть python upgrade.py "шлях до .minecraft" "назва світу" для перевірки. Додайте --apply для запису. Програма розрахована на вихідні 4 239 завдань RC1, 51 розділ та встановлений попередній GTIR. Не запускайте на довільній базі зі сторонніми квестами. Скрипт не переписує QuestProgress. Нижче збережено опис попередньої версії.

# Industrial Renaissance • BetterQuesting 3.8.87-GTNH

В архіві є програма patch.py для Python 3.11+ і двомовна база доповнень payload.json. Встановіть JAR GTIR на клієнт та сервер. Для одиночної гри достатньо клієнта.

1. Зробіть резервну копію світу та каталогу config/betterquesting. Для чинного світу з власними квестами збережіть активну базу командою `/bq_admin default save BeforeGTIR`. Зупиніть гру або сервер.
2. Розпакуйте архів. Із папки патча запустіть команду перевірки, замінивши шлях на шлях вашого інстансу. Для стандартної книги джерелом буде DefaultQuests, для експорту — saved_quests/BeforeGTIR.

```powershell
python patch.py "D:\Instance\.minecraft\config\betterquesting\DefaultQuests" --lang uk_UA --check
python patch.py "D:\Instance\.minecraft\config\betterquesting\DefaultQuests" --lang uk_UA
```

3. Перевірте, що створено config/betterquesting/saved_quests/GTIR. У копії світу з правами адміністратора виконайте `/bq_admin default load GTIR`. Перевірте старі виконані завдання, нагороди й чотири квести складальників. Лише після цього застосовуйте у своєму світі.
4. Для відкату завантажте `/bq_admin default load BeforeGTIR` або відновіть резервну копію. Не запускайте світ із установленими блоками GTIR після вилучення JAR.

Скрипт зберігає UUID оригінальних квестів і дописує примітки до 97, 1598, 770 та 1406. Відсутні прив’язки, конфлікти UUID, повторний патч та наявна цільова папка зупиняють запис. Прапорець B:quests у gtir.cfg контролює створення патча. Опис доповнень у старих квестах залежить від --lang і може бути перекритий перекладом із ресурс-пака. Прогрес гравця зберігає BetterQuesting. Міграцію живих збережень у грі не перевірено.

## English

Use Python 3.11+. Back up your world and quest database. For an existing customized book run `/bq_admin default save BeforeGTIR` first, stop the game and use the saved_quests/BeforeGTIR directory as input. Run both commands above with `--lang en_US` for English annotations. The first command is read-only. The second builds a separate saved_quests/GTIR database. Load it with `/bq_admin default load GTIR` on a test copy first. Check existing completions before deployment. Reload BeforeGTIR or restore the backup to roll back. Never remove the JAR from a world containing GTIR content.
