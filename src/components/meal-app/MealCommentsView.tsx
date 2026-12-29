import { useState } from 'react'
import type { FormEvent } from 'react'
import type { MealLog } from '../../lib/mealLogs'
import { formatDay } from '../../lib/mealDates'
import MealSheet from './MealSheet'

interface MealCommentsViewProps {
  logs: MealLog[]
  onReply: (date: string, reply: string | null) => Promise<void>
}

function ReplySheet({
  log,
  onReply,
  onClose,
}: {
  log: MealLog
  onReply: MealCommentsViewProps['onReply']
  onClose: () => void
}) {
  const [text, setText] = useState(log.client_reply ?? '')
  const [saving, setSaving] = useState(false)
  const [failed, setFailed] = useState(false)

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setSaving(true)
    setFailed(false)
    try {
      await onReply(log.log_date, text.trim() || null)
      onClose()
    } catch (error) {
      console.error('返信の送信に失敗しました', error)
      setSaving(false)
      setFailed(true)
    }
  }

  return (
    <MealSheet title="返信" subtitle={`${formatDay(log.log_date)}の記録`} onClose={onClose}>
      <form className="ma-edit" onSubmit={handleSubmit}>
        <p className="ma-quote">{log.coach_comment}</p>
        <textarea
          className="ma-textarea ma-textarea-tall"
          aria-label="返信"
          value={text}
          onChange={(e) => setText(e.target.value)}
          autoFocus
        />
        {failed && (
          <p className="ma-error" role="alert">
            送れませんでした。書いた内容は残っています。もう一度押してください。
          </p>
        )}
        <button type="submit" className="ma-save" disabled={saving}>
          {saving ? '送信中...' : '返信を送る'}
        </button>
      </form>
    </MealSheet>
  )
}

function MealCommentsView({ logs, onReply }: MealCommentsViewProps) {
  const [replyTo, setReplyTo] = useState<MealLog | null>(null)
  const threads = logs.filter((log) => log.coach_comment || log.memo)

  if (threads.length === 0) {
    return (
      <div className="ma-empty">
        <p>まだコメントはありません。</p>
        <p>記録をつけると、イクマからのコメントがここに届きます。</p>
      </div>
    )
  }

  return (
    <>
      <div className="ma-comments">
        {threads.map((log) => (
          <section key={log.log_date}>
            <p className="ma-comments-date">{formatDay(log.log_date)}の記録</p>
            {log.memo && <p className="ma-bubble ma-bubble-me">{log.memo}</p>}
            {log.coach_comment && (
              <div className="ma-bubble">
                <b>イクマ</b>
                {log.coach_comment}
              </div>
            )}
            {log.client_reply && <p className="ma-bubble ma-bubble-me">{log.client_reply}</p>}
            {log.coach_comment && (
              <button type="button" className="ma-reply" onClick={() => setReplyTo(log)}>
                {log.client_reply ? '返信を直す' : '返信する'}
              </button>
            )}
          </section>
        ))}
      </div>
      {replyTo && <ReplySheet log={replyTo} onReply={onReply} onClose={() => setReplyTo(null)} />}
    </>
  )
}

export default MealCommentsView
