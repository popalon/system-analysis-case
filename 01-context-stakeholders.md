# Контекст и stakeholder map

## Границы
В scope: поиск неизвестной транзакции, получение авторитетного outcome, фиксация evidence, независимое одобрение и атомарное изменение локальных состояний, аудит/эскалация.
Вне scope: повторное списание, refund/chargeback, замена банковского ledger, публичный deployment, реальная бухгалтерия, производство работодателя.

~~~mermaid
flowchart LR
  Customer[Пользователь заказа] -->|order status| Lab[Application Support Lab]
  L2[L2: расследование] -->|case / evidence query| Lab
  L3[L3: независимое решение] -->|approve / reject| Lab
  Lab -->|read-only outcome lookup| Provider[Внешний провайдер]
  Lab --> DB[(Orders / Transactions / Cases / Audit)]
  Owner[Владелец сервиса] -->|policy / SLO| Lab
  Security[Security / audit] -->|access review| Lab
~~~

## Роли и потребности
| Роль | Интерес | Ответственность | Доступ TO-BE |
|---|---|---|---|
| Customer | Достоверный статус без двойного списания | Предоставить order_id | Собственный статус, без внутренних evidence |
| L2 | Быстро диагностировать unknown | Создать case, собрать timeline, запросить проверку | Read/investigate |
| L3 integration engineer | Доказанное решение и корректность интеграции | Проверить evidence, одобрить/отклонить | Approve, не собственный case |
| Service owner | Срок решения и error budget | Утвердить policy и исключения | Отчёт и эскалация |
| Provider | Однозначная идентичность операции | Дать финальный либо unknown outcome | Только integration contract |
| DBA | Целостность и миграции | DB guardrails/restore, без бизнес-угадывания | Операционный доступ по процедуре |
| Security/Audit | Минимизация данных, traceability | Роли/retention/access review | Read audit, без raw credentials |

RACI: создание case — L2 R, service owner A; получение outcome — integration service R, L3 A; финальное одобрение — L3 R, service owner A; аудит — security R/A; техническая миграция — DBA R, backend lead A.
Все роли вымышленные. Их наличие в существующем Lab не предполагается: AS-IS использует один demo Bearer.
