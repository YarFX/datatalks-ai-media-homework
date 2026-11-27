# DataTalks.Club — Production AI Agents for Generative Media (cohort 2026)

Рабочее пространство Ярослава для прохождения курса. Отвечай по-русски; код, комментарии в коде и коммиты — на английском.

## Структура папки

```
datatalks-ai-media/
├── CLAUDE.md        # одна строка: @homework/CLAUDE.md (импортирует этот файл)
├── course/          # мой форк YarFX/production-ai-agents-for-media-generation (remote upstream = DataTalksClub)
└── homework/        # YarFX/datatalks-ai-media-homework (ПУБЛИЧНЫЙ): решения, заметки, результаты
    ├── CLAUDE.md    # этот файл
    ├── hw1/  hw2/  hw3/
    └── capstone/
```

- Не меняй файлы курса внутри `course/` — иначе обновления из upstream начнут конфликтовать. Обновить форк: `git -C course fetch upstream && git -C course merge --ff-only upstream/main && git -C course push origin main`. Нужен ноутбук или скрипт из курса — копируй его в `homework/hwN/` и работай с копией.
- Python-окружение — одно, в `course/` (uv, Python 3.12). Запуск: `cd course && uv sync --extra notebooks && uv run jupyter lab`. Код из `homework/` запускай так: `uv run --project ../course python ...`.
- `homework/` — публичный репозиторий на GitHub; ссылку на него (или на папку `hwN/`) указываю в форме сдачи и в посте Learning in Public. Коммить и пушь туда результаты.

## Ссылки

- Репозиторий курса: https://github.com/DataTalksClub/production-ai-agents-for-media-generation (форк: https://github.com/YarFX/production-ai-agents-for-media-generation)
- Мои домашки: https://github.com/YarFX/datatalks-ai-media-homework
- Документация курса: https://datatalksclub.github.io/docs/courses/production-ai-agents-generative-media/
- Площадка (сдача домашек, дедлайны, лидерборд): https://courses.datatalks.club/production-ai-agents-generative-media/
- Slack: #course-ai-mediagen в workspace datatalks-club
- Nebius Console: https://console.nebius.com/ · Serverless AI Cookbook: https://github.com/nebius/serverless-ai-cookbook/blob/main/templates/README.md

## Модули и дедлайны (UTC, источник — `course/cohorts/2026/`)

| Модуль | Папка | Домашка | Дедлайн |
|---|---|---|---|
| 1. Consistent media generation on serverless GPUs | `01-consistent-media-generation-on-serverless-gpus` | HW1: GPU Media Worker | 2026-11-30 23:59 |
| 2. Multi-agent media workflows | `02-multi-agent-media-workflows` | HW2: Media Agent | 2026-12-07 23:59 |
| 3. Batch media generation at scale | `03-batch-media-generation-at-scale` | HW3: Factory Scale Challenge | 2026-12-14 23:59 |
| 4. Evaluation, observability, production | `04-evaluation-observability-production` | Capstone, попытка 1 | 2027-01-15 23:59 |
| — | — | Capstone, попытка 2 | 2027-01-29 23:59 |

Перед работой над домашкой всегда перечитывай актуальный `course/cohorts/2026/homework/<module>/homework.md` и `homework.yaml` (дедлайны могут сдвигаться — сначала обнови форк из upstream).

## Инфраструктура

- Nebius AI Cloud (Serverless Endpoints, Jobs, DevLab) — GPU-нагрузки; оплата — промокодом AI Cloud из Builder Program.
- Nebius Token Factory — LLM по OpenAI-совместимому API (отдельный промокод).
- Конфиг Nebius CLI лежит в `~/.nebius`.

## Правила безопасности и денег — обязательно

1. **Секреты не коммитить и не выводить в чат — `homework` публичный.** Перед каждым коммитом проверяй `git diff --cached` на токены и ключи. Токены Endpoint, ключи Token Factory, ключи бакетов — только в `.env` (он в .gitignore). Не печатай их значения в ответах.
2. **Перед запуском любого платного ресурса** (Endpoint, Job, DevLab) — назови GPU, preemptible или нет, ожидаемую цену в час и ориентировочную длительность, и дождись моего «да».
3. **После каждого прогона — напомни остановить/удалить** Endpoint, Job и DevLab. Endpoint тарифицируется, пока он RUNNING, даже без запросов; остановленный DevLab продолжает платить за диск, пока его не удалили.
4. По умолчанию выбирай preemptible (spot) GPU — так дешевле и останется больше кредитов на следующие модули.

## Журнал прогресса

Веди короткий лог в `homework/PROGRESS.md`: дата, что сделано, ключевые цифры (модель, GPU, время на ассет, стоимость), что осталось. Ответы на вопросы формы сохраняй в `homework/hwN/answers.md`.
