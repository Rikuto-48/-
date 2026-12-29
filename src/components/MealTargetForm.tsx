import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { supabase } from '../lib/supabaseClient'
import { todayKey } from '../lib/mealDates'
import type { MealTarget } from '../lib/mealTargets'

const FIELDS = [
  { key: 'calories', label: 'カロリー(kcal)', required: true },
  { key: 'protein', label: 'タンパク質(g)', required: true },
  { key: 'fat', label: '脂質(g)・任意', required: false },
  { key: 'carbs', label: '炭水化物(g)・任意', required: false },
] as const

type Draft = Record<(typeof FIELDS)[number]['key'], string>

const EMPTY: Draft = { calories: '', protein: '', fat: '', carbs: '' }

// お客様ごとの1日の目標。保存すると、お客様の画面に「あと○○kcal」と出る
function MealTargetForm({ name }: { name: string }) {
  const [targets, setTargets] = useState<MealTarget[]>([])
  const [draft, setDraft] = useState(EMPTY)
  const [startDate, setStartDate] = useState(todayKey)
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!supabase) return
    let active = true
    void supabase
      .from('meal_targets')
      .select('start_date, calories, protein, fat, carbs')
      .eq('name', name)
      .order('start_date', { ascending: false })
      .then(({ data, error: fetchError }) => {
        if (!active) return
        if (fetchError) {
          setError('目標を読み込めませんでした。SQL(0017)がまだなら、先に実行してください。')
          return
        }
        setTargets(data as MealTarget[])
        const latest = data[0]
        if (latest) {
          setDraft({
            calories: String(latest.calories),
            protein: String(latest.protein),
            fat: latest.fat === null ? '' : String(latest.fat),
            carbs: latest.carbs === null ? '' : String(latest.carbs),
          })
        }
      })
    return () => {
      active = false
    }
  }, [name])

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    if (!supabase) return
    setSaving(true)
    setError(null)
    setMessage(null)
    const target: MealTarget = {
      start_date: startDate,
      calories: Number(draft.calories),
      protein: Number(draft.protein),
      fat: draft.fat ? Number(draft.fat) : null,
      carbs: draft.carbs ? Number(draft.carbs) : null,
    }
    const { error: saveError } = await supabase.from('meal_targets').upsert({ name, ...target })
    setSaving(false)
    if (saveError) {
      console.error('目標の保存に失敗しました', saveError)
      setError('保存できませんでした。もう一度押してください。')
      return
    }
    setTargets((prev) =>
      [target, ...prev.filter((t) => t.start_date !== startDate)].sort((a, b) =>
        b.start_date.localeCompare(a.start_date),
      ),
    )
    setMessage('保存しました。お客様の画面に出ます。')
  }

  async function handleDelete(date: string) {
    if (!supabase || !window.confirm(`${date}からの目標を消しますか?`)) return
    const { error: deleteError } = await supabase
      .from('meal_targets')
      .delete()
      .eq('name', name)
      .eq('start_date', date)
    if (deleteError) {
      setError('消せませんでした。もう一度押してください。')
      return
    }
    setTargets((prev) => prev.filter((t) => t.start_date !== date))
  }

  const { protein, fat, carbs } = draft
  const fromPfc = protein && fat && carbs ? Number(protein) * 4 + Number(fat) * 9 + Number(carbs) * 4 : null

  return (
    <section>
      <h2 className="admin-subtitle">1日の目標</h2>
      <form className="meal-target-form" onSubmit={handleSubmit}>
        {FIELDS.map(({ key, label, required }) => (
          <label key={key}>
            {label}
            <input
              type="number"
              inputMode="numeric"
              min="1"
              step="any"
              required={required}
              value={draft[key]}
              onChange={(e) => setDraft((prev) => ({ ...prev, [key]: e.target.value }))}
            />
          </label>
        ))}
        <label>
          いつから
          <input type="date" required value={startDate} onChange={(e) => setStartDate(e.target.value)} />
        </label>
        <button type="submit" className="primary-button" disabled={saving}>
          {saving ? '保存中...' : '目標を保存'}
        </button>
      </form>
      {fromPfc !== null && (
        <p className="meal-link-note">PFCから計算すると {Math.round(fromPfc).toLocaleString()}kcal です。</p>
      )}
      {message && <p role="status">{message}</p>}
      {error && (
        <p className="form-error" role="alert">
          {error}
        </p>
      )}
      {targets.length === 0 ? (
        <p className="meal-link-note">まだ決めていません。お客様の画面には、食べた量だけが出ます。</p>
      ) : (
        <ul className="meal-target-list">
          {targets.map((t) => (
            <li key={t.start_date}>
              {t.start_date}から:{t.calories}kcal / P{t.protein}g / F{t.fat ?? '-'}g / C{t.carbs ?? '-'}g
              <button type="button" onClick={() => void handleDelete(t.start_date)}>
                消す
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}

export default MealTargetForm
