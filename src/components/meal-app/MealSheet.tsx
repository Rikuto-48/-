import { useEffect, useState } from 'react'
import type { ReactNode } from 'react'

interface Area {
  top: number
  height: number
}

function readArea(): Area | null {
  const viewport = window.visualViewport
  // 指で拡大しているときは、画面の大きさを変えない
  if (!viewport || viewport.scale > 1.01) return null
  return { top: viewport.offsetTop, height: viewport.height }
}

interface MealSheetProps {
  title: string
  subtitle?: string
  onClose: () => void
  children: ReactNode
}

// 上に重ねて出す入力画面。キーボードが出ても保存ボタンが隠れないよう、見えている高さに合わせる
function MealSheet({ title, subtitle, onClose, children }: MealSheetProps) {
  const [area, setArea] = useState<Area | null>(readArea)

  useEffect(() => {
    const viewport = window.visualViewport
    if (!viewport) return
    const update = () => setArea((prev) => readArea() ?? prev)
    viewport.addEventListener('resize', update)
    viewport.addEventListener('scroll', update)
    return () => {
      viewport.removeEventListener('resize', update)
      viewport.removeEventListener('scroll', update)
    }
  }, [])

  return (
    <div
      className="ma-sheet"
      role="dialog"
      aria-modal="true"
      aria-label={title}
      style={area ? { top: area.top, height: area.height } : undefined}
    >
      <header className="ma-header">
        <button type="button" className="ma-header-button" onClick={onClose}>
          ‹ 戻る
        </button>
        <div className="ma-header-center">
          <h2 className="ma-header-title">{title}</h2>
          {subtitle && <p className="ma-header-sub">{subtitle}</p>}
        </div>
        <span className="ma-header-button" />
      </header>
      <div className="ma-sheet-body">{children}</div>
    </div>
  )
}

export default MealSheet
