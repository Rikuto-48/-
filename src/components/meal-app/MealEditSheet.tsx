import { useEffect, useState } from 'react'
import type { ChangeEvent, FormEvent } from 'react'
import { MEAL_TYPES, uploadMealPhoto } from '../../lib/mealLogs'
import type { MealLog, MealLogPatch, MealType } from '../../lib/mealLogs'
import { formatDay } from '../../lib/mealDates'
import MealSheet from './MealSheet'

export type EditTarget = MealType | 'weight' | 'memo'

const TITLES: Record<EditTarget, string> = {
  ...(Object.fromEntries(MEAL_TYPES.map(({ key, label }) => [key, label])) as Record<MealType, string>),
  weight: '体重',
  memo: '一言・質問',
}

function isMeal(target: EditTarget): target is MealType {
  return target !== 'weight' && target !== 'memo'
}

interface MealEditSheetProps {
  target: EditTarget
  date: string
  log: MealLog | undefined
  lastWeight: number | null
  onSave: (patch: MealLogPatch, label: string) => Promise<void>
  onClose: () => void
}

function MealEditSheet({ target, date, log, lastWeight, onSave, onClose }: MealEditSheetProps) {
  const [text, setText] = useState(() => String(log?.[target] ?? ''))
  const [file, setFile] = useState<File | null>(null)
  const [preview, setPreview] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const title = TITLES[target]
  const savedPhoto = isMeal(target) ? (log?.[`${target}_photo_url`] ?? null) : null
  const photo = preview ?? savedPhoto

  useEffect(() => {
    return () => {
      if (preview) URL.revokeObjectURL(preview)
    }
  }, [preview])

  function handlePhoto(e: ChangeEvent<HTMLInputElement>) {
    const selected = e.target.files?.[0]
    if (!selected) return
    setFile(selected)
    setPreview(URL.createObjectURL(selected))
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    const value = text.trim()

    if (target === 'weight' && value && !(Number(value) >= 20 && Number(value) <= 300)) {
      setError('体重は、72.4 のように数字で入れてください。')
      return
    }

    setSaving(true)
    setError(null)
    try {
      const patch: MealLogPatch = {}
      if (target === 'weight') patch.weight = value ? Number(value) : null
      else patch[target] = value || null
      if (isMeal(target) && file) patch[`${target}_photo_url`] = await uploadMealPhoto(file)
      await onSave(patch, title)
    } catch (saveError) {
      console.error('食事記録の保存に失敗しました', saveError)
      setSaving(false)
      setError('保存できませんでした。書いた内容は残っています。もう一度押してください。')
    }
  }

  return (
    <MealSheet title={title} subtitle={formatDay(date)} onClose={onClose}>
      <form className="ma-edit" onSubmit={handleSubmit}>
        {isMeal(target) && (
          <label className={`ma-photo${photo ? ' ma-photo-filled' : ''}`}>
            {photo ? (
              <img src={photo} alt={`${title}の写真`} />
            ) : (
              <span className="ma-photo-plus">+</span>
            )}
            <span className="ma-photo-text">{photo ? '写真を変える' : '写真を撮る・選ぶ'}</span>
            <input type="file" accept="image/*" onChange={handlePhoto} />
          </label>
        )}

        {target === 'weight' ? (
          <div className="ma-weight-input">
            <input
              type="number"
              inputMode="decimal"
              step="0.1"
              aria-label="体重(kg)"
              placeholder={lastWeight === null ? '' : String(lastWeight)}
              value={text}
              onChange={(e) => setText(e.target.value)}
              autoFocus
            />
            <span>kg</span>
          </div>
        ) : (
          <textarea
            className={isMeal(target) ? 'ma-textarea' : 'ma-textarea ma-textarea-tall'}
            aria-label={isMeal(target) ? `${title}の内容` : title}
            placeholder={
              isMeal(target)
                ? '文字だけでもOK\n例:ご飯 茶碗1杯、鶏むね肉'
                : '例:昼が外食のとき、何を選べばいいですか?'
            }
            value={text}
            onChange={(e) => setText(e.target.value)}
          />
        )}
        {target === 'weight' && lastWeight !== null && (
          <p className="ma-note">前回は {lastWeight}kg でした</p>
        )}

        {error && (
          <p className="ma-error" role="alert">
            {error}
          </p>
        )}
        <button type="submit" className="ma-save" disabled={saving}>
          {saving ? '保存中...' : `${title}を保存する`}
        </button>
      </form>
    </MealSheet>
  )
}

export default MealEditSheet
