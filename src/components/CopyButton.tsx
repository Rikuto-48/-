import { useState } from 'react'

function CopyButton({ text, label }: { text: string; label: string }) {
  const [result, setResult] = useState<{ text: string; message: string } | null>(null)

  async function handleCopy() {
    try {
      await navigator.clipboard.writeText(text)
      setResult({ text, message: 'コピーしました' })
    } catch {
      window.prompt('コピーできませんでした。下のリンクを長押しでコピーしてください。', text)
    }
  }

  return (
    <button type="button" className="meal-comment-save" onClick={handleCopy}>
      {result?.text === text ? result.message : label}
    </button>
  )
}

export default CopyButton
