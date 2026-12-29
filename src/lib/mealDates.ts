export const WEEKDAY_LABELS = ['日', '月', '火', '水', '木', '金', '土']

export function toDateKey(year: number, month: number, day: number): string {
  return `${year}-${String(month + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`
}

function parse(dateKey: string): Date {
  const [year, month, day] = dateKey.split('-').map(Number)
  return new Date(year, month - 1, day)
}

export function todayKey(): string {
  const now = new Date()
  return toDateKey(now.getFullYear(), now.getMonth(), now.getDate())
}

export function addDays(dateKey: string, delta: number): string {
  const d = parse(dateKey)
  d.setDate(d.getDate() + delta)
  return toDateKey(d.getFullYear(), d.getMonth(), d.getDate())
}

export function weekdayOf(dateKey: string): string {
  return WEEKDAY_LABELS[parse(dateKey).getDay()]
}

export function formatDay(dateKey: string): string {
  const d = parse(dateKey)
  return `${d.getMonth() + 1}月${d.getDate()}日(${WEEKDAY_LABELS[d.getDay()]})`
}

export function buildCalendarCells(year: number, month: number): (string | null)[] {
  const blanks = new Date(year, month, 1).getDay()
  const days = new Date(year, month + 1, 0).getDate()
  return [
    ...Array.from({ length: blanks }, () => null),
    ...Array.from({ length: days }, (_, i) => toDateKey(year, month, i + 1)),
  ]
}

// 今日(まだなら昨日)から、記録が続いている日数
export function countStreak(recordedDates: Set<string>, today: string): number {
  let cursor = recordedDates.has(today) ? today : addDays(today, -1)
  let streak = 0
  while (recordedDates.has(cursor)) {
    streak += 1
    cursor = addDays(cursor, -1)
  }
  return streak
}
