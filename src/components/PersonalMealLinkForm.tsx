import { useState } from 'react'
import type { FormEvent } from 'react'
import { buildPersonalMealUrl, createPersonalMealName } from '../lib/mealPersonalLink'
import { supabase } from '../lib/supabaseClient'
import CopyButton from './CopyButton'

function PersonalMealLinkForm() {
  const [displayName, setDisplayName] = useState('')
  const [personalName, setPersonalName] = useState<string | null>(null)

  const [saving, setSaving] = useState(false)
  const [failed, setFailed] = useState(false)

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    if (!displayName.trim() || !supabase) return
    setSaving(true)
    setFailed(false)
    setPersonalName(null)
    const name = createPersonalMealName(displayName)
    // 登録した名前だけが記録を使える。登録できなければ、使えないリンクを渡さないように出さない
    const { error } = await supabase.from('meal_clients').insert({ name })
    setSaving(false)
    if (error) {
      console.error('専用リンクの登録に失敗しました', error)
      setFailed(true)
      return
    }
    setPersonalName(name)
    setDisplayName('')
  }

  return (
    <section className="meal-link-section">
      <h2 className="admin-subtitle">お客様の専用リンクを作る</h2>
      <form className="admin-form admin-form-inline" onSubmit={handleSubmit}>
        <input
          value={displayName}
          onChange={(e) => setDisplayName(e.target.value)}
          placeholder="お客様の名前(例:山田)"
          aria-label="お客様の名前"
          maxLength={20}
          required
        />
        <button type="submit" className="primary-button" disabled={saving}>
          {saving ? '作っています...' : 'リンクを作る'}
        </button>
      </form>
      {failed && (
        <p className="form-error" role="alert">
          リンクを作れませんでした。もう一度押してください。続くときは、SQL(0018)を実行したか確認してください。
        </p>
      )}

      {personalName && (
        <div className="meal-link-result">
          <p className="meal-link-name">{personalName}</p>
          <p className="meal-link-url">{buildPersonalMealUrl(personalName)}</p>
          <CopyButton text={buildPersonalMealUrl(personalName)} label="リンクをコピー" />
          <p className="meal-link-note">
            先にコピーして、本人のLINEに送ってください。最初の記録が届くまで、下の一覧には出ません。
            もう一度「リンクを作る」を押すと、別のリンクになります。
          </p>
        </div>
      )}
    </section>
  )
}

export default PersonalMealLinkForm
