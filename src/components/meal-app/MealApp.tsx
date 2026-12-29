import { useCallback, useEffect, useMemo, useState } from 'react'
import { fetchMealLogs, hasRecord, MEAL_TYPES, saveClientReply, saveMealPatch, updateNutrition } from '../../lib/mealLogs'
import type { MealLog, MealLogPatch } from '../../lib/mealLogs'
import { countStreak, formatDay, todayKey } from '../../lib/mealDates'
import { fetchMealTargets, targetOn } from '../../lib/mealTargets'
import type { MealTarget } from '../../lib/mealTargets'
import { getSeenComments, saveSeenComments } from '../../lib/mealLogStorage'
import { getMealDisplayName } from '../../lib/mealPersonalLink'
import MealCommentsView from './MealCommentsView'
import MealDayView from './MealDayView'
import MealEditSheet from './MealEditSheet'
import type { EditTarget } from './MealEditSheet'
import MealHistoryView from './MealHistoryView'
import MealSheet from './MealSheet'
import './meal-app.css'

type Tab = 'day' | 'history' | 'comments'

const TABS: { key: Tab; label: string }[] = [
  { key: 'day', label: '記録' },
  { key: 'history', label: 'これまで' },
  { key: 'comments', label: 'コメント' },
]

function commentKeys(logs: MealLog[]): string[] {
  return logs.flatMap((log) => (log.coach_comment ? [`${log.log_date}:${log.coach_comment}`] : []))
}

interface MealAppProps {
  name: string
  onLeave: () => void
}

function MealApp({ name, onLeave }: MealAppProps) {
  const [today, setToday] = useState(todayKey)
  const [date, setDate] = useState(today)
  const [tab, setTab] = useState<Tab>('day')
  const [logs, setLogs] = useState<MealLog[] | null>(null)
  const [targets, setTargets] = useState<MealTarget[]>([])
  const [loadFailed, setLoadFailed] = useState(false)
  const [seen, setSeen] = useState(() => getSeenComments(name))
  const [editing, setEditing] = useState<EditTarget | null>(null)
  const [menuOpen, setMenuOpen] = useState(false)
  const [estimatingDate, setEstimatingDate] = useState<string | null>(null)
  const [toast, setToast] = useState<string | null>(null)

  const load = useCallback(async () => {
    try {
      const [latest, latestTargets] = await Promise.all([fetchMealLogs(name), fetchMealTargets(name)])
      setLogs(latest)
      setTargets(latestTargets)
      setLoadFailed(false)
    } catch (error) {
      console.error('記録の取得に失敗しました', error)
      setLoadFailed(true)
    }
  }, [name])

  useEffect(() => {
    void load()
    // ホーム画面に置くと開きっぱなしになるため、戻ってきたときに日付とコメントを新しくする
    const refresh = () => {
      if (document.visibilityState !== 'visible') return
      setToday(todayKey())
      void load()
    }
    document.addEventListener('visibilitychange', refresh)
    return () => document.removeEventListener('visibilitychange', refresh)
  }, [load])

  // 日付が変わったら、今日の画面に進める
  const [shownToday, setShownToday] = useState(today)
  if (shownToday !== today) {
    setShownToday(today)
    if (date === shownToday && !editing) setDate(today)
  }

  useEffect(() => {
    if (!toast) return
    const timer = window.setTimeout(() => setToast(null), 2200)
    return () => window.clearTimeout(timer)
  }, [toast])

  const logsByDate = useMemo(() => new Map((logs ?? []).map((log) => [log.log_date, log])), [logs])
  const unreadCount = commentKeys(logs ?? []).filter((key) => !seen.includes(key)).length
  const streak = countStreak(
    new Set((logs ?? []).filter((log) => hasRecord(log)).map((log) => log.log_date)),
    today,
  )
  const lastWeight = (logs ?? []).find((log) => log.weight !== null && log.log_date < date)?.weight ?? null

  function openTab(next: Tab) {
    setTab(next)
    if (next === 'comments' && logs) {
      const keys = commentKeys(logs)
      setSeen(keys)
      saveSeenComments(name, keys)
    }
  }

  function openDate(next: string) {
    setDate(next)
    setTab('day')
  }

  async function estimate(log: MealLog) {
    setEstimatingDate(log.log_date)
    const estimated = await updateNutrition(name, log)
    setEstimatingDate((value) => (value === log.log_date ? null : value))
    if (estimated) setLogs(estimated)
  }

  async function handleSave(patch: MealLogPatch, label: string) {
    const previous = logsByDate.get(date)
    const saved = await saveMealPatch(name, date, patch)
    setLogs(saved)
    setEditing(null)
    setToast(`${label}を保存しました`)

    const current = saved.find((log) => log.log_date === date)
    const textChanged = MEAL_TYPES.some(
      ({ key }) => key in patch && (patch[key] ?? null) !== (previous?.[key] ?? null),
    )
    if (current && textChanged) await estimate(current)
  }

  async function handleReply(targetDate: string, reply: string | null) {
    await saveClientReply(name, targetDate, reply)
    setLogs((prev) =>
      (prev ?? []).map((log) => (log.log_date === targetDate ? { ...log, client_reply: reply } : log)),
    )
    setToast('返信を送りました')
  }

  const titles: Record<Tab, string> = {
    day: formatDay(date),
    history: 'これまでの記録',
    comments: 'コメント',
  }

  return (
    <div className="lp ma">
      <header className="ma-header">
        <div>
          <h1 className="ma-header-title">{titles[tab]}</h1>
          <p className="ma-header-sub">
            {getMealDisplayName(name)}さん専用
            {streak >= 2 && <span className="ma-streak">{streak}日続いています</span>}
          </p>
        </div>
        <button type="button" className="ma-menu-button" onClick={() => setMenuOpen(true)}>
          使い方
        </button>
      </header>

      <main className="ma-main">
        {loadFailed && (
          <div className="ma-load-error" role="alert">
            <span>記録を読み込めませんでした。</span>
            <button type="button" onClick={() => void load()}>
              もう一度読む
            </button>
          </div>
        )}
        {!logs && !loadFailed && <p className="ma-empty">読み込み中...</p>}
        {logs && tab === 'day' && (
          <MealDayView
            date={date}
            today={today}
            logsByDate={logsByDate}
            unreadCount={unreadCount}
            estimating={estimatingDate === date}
            target={targetOn(targets, date)}
            onSelectDate={setDate}
            onEdit={setEditing}
            onOpenComments={() => openTab('comments')}
            onRetryNutrition={() => {
              const log = logsByDate.get(date)
              if (log) void estimate(log)
            }}
          />
        )}
        {logs && tab === 'history' && (
          <MealHistoryView
            today={today}
            date={date}
            logs={logs}
            logsByDate={logsByDate}
            onSelectDate={openDate}
          />
        )}
        {logs && tab === 'comments' && <MealCommentsView logs={logs} onReply={handleReply} />}
      </main>

      <nav className="ma-nav" aria-label="画面の切り替え">
        {TABS.map(({ key, label }) => (
          <button
            key={key}
            type="button"
            className={tab === key ? 'is-active' : ''}
            aria-current={tab === key ? 'page' : undefined}
            onClick={() => openTab(key)}
          >
            {label}
            {key === 'comments' && unreadCount > 0 && <i aria-label={`新しいコメント${unreadCount}件`}>{unreadCount}</i>}
          </button>
        ))}
      </nav>

      {toast && (
        <p className="ma-toast" role="status">
          ✓ {toast}
        </p>
      )}

      {editing && (
        <MealEditSheet
          target={editing}
          date={date}
          log={logsByDate.get(date)}
          lastWeight={lastWeight}
          onSave={handleSave}
          onClose={() => setEditing(null)}
        />
      )}

      {menuOpen && (
        <MealSheet title="使い方" onClose={() => setMenuOpen(false)}>
          <div className="ma-help">
            <section>
              <h3>記録のしかた</h3>
              <p>写真か文字を入れるだけです。体重だけ、1食だけでも大丈夫です。</p>
            </section>
            <section>
              <h3>ホーム画面に置く</h3>
              <p>LINEで開いているときは、先にSafariかChromeで開き直してください。</p>
              <p>
                <b>iPhone</b> 共有ボタン →「ホーム画面に追加」
              </p>
              <p>
                <b>Android</b> 右上のメニュー →「ホーム画面に追加」
              </p>
            </section>
            <section>
              <h3>カロリーの計算</h3>
              <p>
                食事の文字だけをGoogleのAIに送って計算します。名前・写真・体重は送りません。食事の欄には、食べたものだけを書いてください。
              </p>
            </section>
            <section>
              <h3>お願い</h3>
              <p>このページのリンクは、他の人に送らないでください。</p>
              <button type="button" className="ma-leave" onClick={onLeave}>
                本人ではない方はこちら
              </button>
            </section>
          </div>
        </MealSheet>
      )}
    </div>
  )
}

export default MealApp
