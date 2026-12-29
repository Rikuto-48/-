import { useState } from 'react'
import WeightTrendChart from '../WeightTrendChart'
import { hasRecord } from '../../lib/mealLogs'
import type { MealLog } from '../../lib/mealLogs'
import { WEEKDAY_LABELS, buildCalendarCells } from '../../lib/mealDates'

const CHART_POINTS = 30

interface MealHistoryViewProps {
  today: string
  date: string
  logs: MealLog[]
  logsByDate: Map<string, MealLog>
  onSelectDate: (date: string) => void
}

function MealHistoryView({ today, date, logs, logsByDate, onSelectDate }: MealHistoryViewProps) {
  const [month, setMonth] = useState(() => {
    const [y, m] = date.split('-').map(Number)
    return new Date(y, m - 1, 1)
  })
  const year = month.getFullYear()
  const monthIndex = month.getMonth()
  const monthKey = `${year}-${String(monthIndex + 1).padStart(2, '0')}`
  const recordedDays = logs.filter((log) => log.log_date.startsWith(monthKey) && hasRecord(log)).length

  const weights = logs
    .flatMap((log) => (log.weight === null ? [] : [{ date: log.log_date, weight: log.weight }]))
    .reverse()
  const first = weights[0]
  const latest = weights[weights.length - 1]
  const diff = first && latest ? Math.round((latest.weight - first.weight) * 10) / 10 : 0

  return (
    <div className="ma-history">
      <section className="ma-card">
        <div className="ma-month">
          <button type="button" aria-label="前の月" onClick={() => setMonth(new Date(year, monthIndex - 1, 1))}>
            ‹
          </button>
          <p>
            {year}年{monthIndex + 1}月<small>記録 {recordedDays}日</small>
          </p>
          <button
            type="button"
            aria-label="次の月"
            disabled={monthKey >= today.slice(0, 7)}
            onClick={() => setMonth(new Date(year, monthIndex + 1, 1))}
          >
            ›
          </button>
        </div>
        <div className="ma-calendar">
          {WEEKDAY_LABELS.map((label) => (
            <span key={label} className="ma-calendar-head">
              {label}
            </span>
          ))}
          {buildCalendarCells(year, monthIndex).map((day, i) =>
            day ? (
              <button
                key={day}
                type="button"
                disabled={day > today}
                className={`${hasRecord(logsByDate.get(day)) ? 'is-done' : ''}${day === today ? ' is-today' : ''}`}
                onClick={() => onSelectDate(day)}
              >
                {Number(day.slice(8))}
              </button>
            ) : (
              <span key={`blank-${i}`} />
            ),
          )}
        </div>
      </section>

      <section className="ma-card ma-chart">
        {first && latest ? (
          <>
            <p className="ma-chart-title">
              体重 <b>{latest.weight}</b>kg
              {weights.length > 1 && (
                <small>
                  最初の記録から {diff > 0 ? '+' : ''}
                  {diff}kg
                </small>
              )}
            </p>
            <div className="ma-chart-area">
              <WeightTrendChart points={weights.slice(-CHART_POINTS)} />
            </div>
          </>
        ) : (
          <p className="ma-note">体重を記録すると、ここにグラフが出ます。</p>
        )}
      </section>
    </div>
  )
}

export default MealHistoryView
