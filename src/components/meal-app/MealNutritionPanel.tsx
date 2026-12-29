import { MEAL_TYPES } from '../../lib/mealLogs'
import type { MealLog } from '../../lib/mealLogs'
import { eatenOf, noticeFor } from '../../lib/mealTargets'
import type { MealTarget } from '../../lib/mealTargets'

interface MealNutritionPanelProps {
  log: MealLog | undefined
  target: MealTarget | null
  isToday: boolean
  estimating: boolean
  onRetry: () => void
}

function Remaining({ eaten, target, unit }: { eaten: number; target: number; unit: string }) {
  const rest = Math.round(target) - Math.round(eaten)
  if (rest === 0) return <b className="ma-rest">ちょうど</b>
  return (
    <span className={`ma-rest${rest < 0 ? ' is-over' : ''}`}>
      {rest > 0 ? 'あと' : '超過'}
      <b>{Math.abs(rest).toLocaleString()}</b>
      {unit}
    </span>
  )
}

function Bar({ eaten, target }: { eaten: number; target: number }) {
  return (
    <span className={`ma-bar${eaten > target ? ' is-over' : ''}`}>
      <i style={{ width: `${Math.min(100, (eaten / target) * 100)}%` }} />
    </span>
  )
}

// 1日のカロリーとPFC。目標が決まっている人には「あといくつ」を大きく出す
function MealNutritionPanel({ log, target, isToday, estimating, onRetry }: MealNutritionPanelProps) {
  const eaten = eatenOf(log)
  const photoOnly = MEAL_TYPES.some(({ key }) => log?.[`${key}_photo_url`] && !log[key])

  if (!eaten) {
    // 計算が止まっていても、目標は見えるようにする
    const goals = target && [
      `${Math.round(target.calories).toLocaleString()}kcal`,
      `タンパク質${Math.round(target.protein)}g`,
      ...(target.fat ? [`脂質${Math.round(target.fat)}g`] : []),
      ...(target.carbs ? [`炭水化物${Math.round(target.carbs)}g`] : []),
    ]
    return (
      <div className="ma-panel">
        {goals && <p className="ma-goals">目標 {goals.join('・')}</p>}
        <div className="ma-panel-wait">
          {estimating ? (
            <span>食べた量を計算中...</span>
          ) : (
            <>
              <span>食べた量を計算できませんでした。記録は保存されています</span>
              <button type="button" onClick={onRetry}>
                もう一度
              </button>
            </>
          )}
        </div>
      </div>
    )
  }

  const notice = target && !estimating ? noticeFor(log, target, isToday) : null
  const items = [
    { label: 'タンパク質', eaten: eaten.protein, target: target?.protein ?? null },
    { label: '脂質', eaten: eaten.fat, target: target?.fat ?? null },
    { label: '炭水化物', eaten: eaten.carbs, target: target?.carbs ?? null },
  ]

  let note = 'AIの目安です。ずれることがあります'
  if (estimating) note = '計算中です...'
  else if (photoOnly) note = '写真だけの食事は入っていません。文字も書くと計算されます'
  else if (eaten.calories === 0) note = '食べたものを文字で書くと、ここに数字が出ます'
  else if (!target) note = 'AIの目安です。目標が決まると「あと何g」が出ます'

  return (
    <div className={`ma-panel${estimating ? ' is-estimating' : ''}`}>
      <div className="ma-panel-calories">
        {target ? (
          <>
            <Remaining eaten={eaten.calories} target={target.calories} unit="kcal" />
            <small>
              {Math.round(eaten.calories).toLocaleString()} / 目標{Math.round(target.calories).toLocaleString()}
            </small>
          </>
        ) : (
          <>
            <span className="ma-rest">
              <b>{Math.round(eaten.calories).toLocaleString()}</b>kcal
            </span>
            <small>食べた量</small>
          </>
        )}
      </div>
      {target && <Bar eaten={eaten.calories} target={target.calories} />}
      <div className="ma-panel-items">
        {items.map((item) => (
          <div key={item.label}>
            <small>{item.label}</small>
            {item.target ? (
              <>
                <Remaining eaten={item.eaten} target={item.target} unit="g" />
                <Bar eaten={item.eaten} target={item.target} />
              </>
            ) : (
              <span className="ma-rest">
                <b>{Math.round(item.eaten)}</b>g
              </span>
            )}
          </div>
        ))}
      </div>
      {notice && (
        <p className={`ma-notice is-${notice.level}`} role="status">
          {notice.text}
        </p>
      )}
      <p className="ma-panel-note">{note}</p>
    </div>
  )
}

export default MealNutritionPanel
