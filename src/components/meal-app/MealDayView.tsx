import { MEAL_TYPES, hasRecord } from '../../lib/mealLogs'
import type { MealLog } from '../../lib/mealLogs'
import { addDays, weekdayOf } from '../../lib/mealDates'
import type { EditTarget } from './MealEditSheet'

interface MealDayViewProps {
  date: string
  today: string
  logsByDate: Map<string, MealLog>
  unreadCount: number
  estimating: boolean
  onSelectDate: (date: string) => void
  onEdit: (target: EditTarget) => void
  onOpenComments: () => void
}

function MealDayView({
  date,
  today,
  logsByDate,
  unreadCount,
  estimating,
  onSelectDate,
  onEdit,
  onOpenComments,
}: MealDayViewProps) {
  const log = logsByDate.get(date)
  const lastDay = date > addDays(today, -7) ? today : date
  const week = Array.from({ length: 7 }, (_, i) => addDays(lastDay, i - 6))

  return (
    <div className="ma-day">
      <div className="ma-week">
        {week.map((day) => (
          <button
            key={day}
            type="button"
            className={`ma-week-day${day === date ? ' is-selected' : ''}`}
            aria-current={day === date ? 'date' : undefined}
            onClick={() => onSelectDate(day)}
          >
            <span>{day === today ? '今日' : weekdayOf(day)}</span>
            <b>{Number(day.slice(8))}</b>
            <i className={hasRecord(logsByDate.get(day)) ? 'is-done' : ''} />
          </button>
        ))}
      </div>

      {unreadCount > 0 && (
        <button type="button" className="ma-unread" onClick={onOpenComments}>
          <span>イクマから新しいコメント</span>
          <span>見る ›</span>
        </button>
      )}

      <div className="ma-pair">
        <button type="button" className="ma-tile" onClick={() => onEdit('weight')}>
          <span className="ma-tile-label">体重</span>
          {log && log.weight !== null ? (
            <span className="ma-tile-weight">
              {log.weight}
              <small>kg</small>
            </span>
          ) : (
            <span className="ma-tile-empty">+ 入力</span>
          )}
        </button>
        <button type="button" className="ma-tile" onClick={() => onEdit('memo')}>
          <span className="ma-tile-label">一言・質問</span>
          <span className={log?.memo ? 'ma-tile-memo' : 'ma-tile-empty'}>{log?.memo || '+ 書く'}</span>
        </button>
      </div>

      <div className="ma-meals">
        {MEAL_TYPES.map(({ key, label }) => {
          const text = log?.[key]
          const photo = log?.[`${key}_photo_url`]
          const done = !!(text || photo)
          return (
            <button
              key={key}
              type="button"
              className={`ma-meal${photo ? ' has-photo' : ''}${done ? ' is-done' : ''}`}
              onClick={() => onEdit(key)}
            >
              {photo && <img src={photo} alt="" />}
              <span className="ma-meal-head">
                {label}
                {done && <span aria-label="記録済み">✓</span>}
              </span>
              {done ? (
                text && <span className="ma-meal-text">{text}</span>
              ) : (
                <span className="ma-meal-plus">
                  <b>+</b>
                  <span>{key === 'snack' ? '食べた日だけ' : '写真か文字'}</span>
                </span>
              )}
            </button>
          )
        })}
      </div>

      {(estimating || (log && log.estimated_calories !== null)) && (
        <div className="ma-nutrition">
          {estimating ? (
            <span>カロリーの目安を計算中...</span>
          ) : (
            <>
              <span>
                <b>{Math.round(log?.estimated_calories ?? 0).toLocaleString()}</b>kcal
              </span>
              <span>
                タンパク質<b>{Math.round(log?.estimated_protein ?? 0)}</b>g
              </span>
              <span>
                脂質<b>{Math.round(log?.estimated_fat ?? 0)}</b>g
              </span>
              <span>
                炭水化物<b>{Math.round(log?.estimated_carbs ?? 0)}</b>g
              </span>
              <small>文字の内容からAIが出した目安です。正確な値ではありません</small>
            </>
          )}
        </div>
      )}
    </div>
  )
}

export default MealDayView
