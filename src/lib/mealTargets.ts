import { supabase } from './supabaseClient'
import { MEAL_TYPES } from './mealLogs'
import type { MealLog } from './mealLogs'

export interface MealTarget {
  start_date: string
  calories: number
  protein: number
  fat: number | null
  carbs: number | null
}

// 目標がなくても記録はできるため、取れなかったときは「目標なし」として続ける
export async function fetchMealTargets(name: string): Promise<MealTarget[]> {
  if (!supabase) return []
  const { data, error } = await supabase.rpc('get_my_meal_targets', { p_name: name })
  if (error) {
    console.error('目標の取得に失敗しました', error)
    return []
  }
  return (data as MealTarget[]) ?? []
}

export function targetOn(targets: MealTarget[], date: string): MealTarget | null {
  return targets.reduce<MealTarget | null>(
    (found, target) =>
      target.start_date <= date && (!found || target.start_date > found.start_date) ? target : found,
    null,
  )
}

export interface Eaten {
  calories: number
  protein: number
  fat: number
  carbs: number
}

// 食事の文字がなければ0。文字はあるのに計算できていなければnull
export function eatenOf(log: MealLog | undefined): Eaten | null {
  if (!log || !MEAL_TYPES.some(({ key }) => log[key])) return { calories: 0, protein: 0, fat: 0, carbs: 0 }
  if (log.estimated_calories === null) return null
  return {
    calories: log.estimated_calories,
    protein: log.estimated_protein ?? 0,
    fat: log.estimated_fat ?? 0,
    carbs: log.estimated_carbs ?? 0,
  }
}

// AIの目安はずれることがあるため、目標から大きく離れたときだけ知らせる
const TOO_MUCH = 1.2
const TOO_LITTLE = 0.7

export interface MealNotice {
  level: 'warn' | 'good'
  text: string
}

export function noticeFor(log: MealLog | undefined, target: MealTarget, isToday: boolean): MealNotice | null {
  const eaten = eatenOf(log)
  if (!log || !eaten || eaten.calories === 0) return null

  const over = Math.round(eaten.calories - target.calories)
  if (eaten.calories > target.calories * TOO_MUCH) {
    return {
      level: 'warn',
      text: `食べすぎの目安です(+${over.toLocaleString()}kcal)。次の食事は抜かず、いつもの量に戻しましょう。`,
    }
  }

  // 途中の時間や書き忘れの日に「少ない」と出さないよう、朝昼夜の文字がそろった日だけ見る
  if (!log.breakfast || !log.lunch || !log.dinner) return null
  if (eaten.calories < target.calories * TOO_LITTLE) {
    return {
      level: 'warn',
      text: `食べる量が少なすぎる目安です。${isToday ? '書き忘れがなければ、もう少し食べましょう。' : '書き忘れがないか見てみましょう。'}`,
    }
  }
  if (eaten.protein < target.protein * TOO_LITTLE) {
    return { level: 'warn', text: 'タンパク質が足りない目安です。肉・魚・卵を1品足してみましょう。' }
  }
  if (over <= target.calories * 0.1 && over >= target.calories * -0.1 && eaten.protein >= target.protein * 0.9) {
    return { level: 'good', text: 'カロリーもタンパク質も、目標どおりです。' }
  }
  return null
}
