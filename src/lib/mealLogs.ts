import { supabase } from './supabaseClient'
import { compressImage } from './compressImage'

export type MealType = 'breakfast' | 'lunch' | 'dinner' | 'snack'

export const MEAL_TYPES: { key: MealType; label: string }[] = [
  { key: 'breakfast', label: '朝食' },
  { key: 'lunch', label: '昼食' },
  { key: 'dinner', label: '夕食' },
  { key: 'snack', label: '間食' },
]

type MealTexts = Record<MealType, string | null>
type MealPhotos = Record<`${MealType}_photo_url`, string | null>

interface NutritionFields {
  estimated_calories: number | null
  estimated_protein: number | null
  estimated_fat: number | null
  estimated_carbs: number | null
}

export interface MealLog extends MealTexts, MealPhotos, NutritionFields {
  log_date: string
  weight: number | null
  memo: string | null
  coach_comment: string | null
  client_reply: string | null
}

export type MealLogPatch = Partial<Omit<MealLog, 'log_date' | 'coach_comment' | 'client_reply'>>

function emptyLog(logDate: string): MealLog {
  return {
    log_date: logDate,
    breakfast: null,
    lunch: null,
    dinner: null,
    snack: null,
    breakfast_photo_url: null,
    lunch_photo_url: null,
    dinner_photo_url: null,
    snack_photo_url: null,
    weight: null,
    memo: null,
    coach_comment: null,
    client_reply: null,
    estimated_calories: null,
    estimated_protein: null,
    estimated_fat: null,
    estimated_carbs: null,
  }
}

function client() {
  if (!supabase) throw new Error('接続の設定がありません')
  return supabase
}

export async function fetchMealLogs(name: string): Promise<MealLog[]> {
  const { data, error } = await client().rpc('get_my_meal_logs', { p_name: name })
  if (error) throw new Error(error.message)
  return (data as MealLog[]) ?? []
}

// 保存は1日分をまるごと上書きするため、同時に走ると片方の内容が消える。必ず順番に行う
let saveQueue: Promise<unknown> = Promise.resolve()

function inOrder<T>(task: () => Promise<T>): Promise<T> {
  const result = saveQueue.then(task, task)
  saveQueue = result.catch(() => undefined)
  return result
}

async function mergeAndSave(
  name: string,
  logDate: string,
  makePatch: (current: MealLog) => MealLogPatch | null,
): Promise<MealLog[]> {
  // 直前の記録を読み直してから足す。読めなかったときは、消さないように保存もしない
  const logs = await fetchMealLogs(name)
  const current = logs.find((log) => log.log_date === logDate) ?? emptyLog(logDate)
  const patch = makePatch(current)
  if (!patch) return logs

  const next = { ...current, ...patch }
  const { error } = await client().rpc('upsert_meal_log', {
    p_name: name,
    p_log_date: logDate,
    p_breakfast: next.breakfast,
    p_lunch: next.lunch,
    p_dinner: next.dinner,
    p_snack: next.snack,
    p_weight: next.weight,
    p_memo: next.memo,
    p_breakfast_photo_url: next.breakfast_photo_url,
    p_lunch_photo_url: next.lunch_photo_url,
    p_dinner_photo_url: next.dinner_photo_url,
    p_snack_photo_url: next.snack_photo_url,
    p_estimated_calories: next.estimated_calories,
    p_estimated_protein: next.estimated_protein,
    p_estimated_fat: next.estimated_fat,
    p_estimated_carbs: next.estimated_carbs,
  })
  if (error) throw new Error(error.message)

  return [next, ...logs.filter((log) => log.log_date !== logDate)].sort((a, b) =>
    b.log_date.localeCompare(a.log_date),
  )
}

// 渡した項目だけを変え、その日のほかの記録は残す
export function saveMealPatch(name: string, logDate: string, patch: MealLogPatch): Promise<MealLog[]> {
  return inOrder(() => mergeAndSave(name, logDate, () => patch))
}

function sameMealTexts(a: MealTexts, b: MealTexts): boolean {
  return MEAL_TYPES.every(({ key }) => a[key] === b[key])
}

// カロリー・PFCの目安。補助の機能なので、失敗したらnullを返して記録はそのまま残す
export async function updateNutrition(name: string, log: MealLog): Promise<MealLog[] | null> {
  if (!MEAL_TYPES.some(({ key }) => log[key])) return null
  try {
    const { data, error } = await client().functions.invoke('estimate-meal-nutrition', {
      body: {
        name,
        breakfast: log.breakfast ?? '',
        lunch: log.lunch ?? '',
        dinner: log.dinner ?? '',
        snack: log.snack ?? '',
      },
    })
    if (error || !data?.ok) {
      console.error('カロリー・PFC推定に失敗しました', error ?? data)
      return null
    }
    return await inOrder(() =>
      mergeAndSave(name, log.log_date, (current) =>
        // 計算している間に食事が書き換わっていたら、古い目安は入れない
        sameMealTexts(current, log)
          ? {
              estimated_calories: data.calories,
              estimated_protein: data.protein,
              estimated_fat: data.fat,
              estimated_carbs: data.carbs,
            }
          : null,
      ),
    )
  } catch (error) {
    console.error('カロリー・PFC推定に失敗しました', error)
    return null
  }
}

export async function uploadMealPhoto(file: File): Promise<string> {
  const compressed = await compressImage(file)
  const path = `${crypto.randomUUID()}.jpg`
  const bucket = client().storage.from('meal-photos')
  const { error } = await bucket.upload(path, compressed, { contentType: 'image/jpeg' })
  if (error) throw error
  return bucket.getPublicUrl(path).data.publicUrl
}

export async function saveClientReply(name: string, logDate: string, reply: string | null) {
  const { error } = await client().rpc('set_client_reply', {
    p_name: name,
    p_log_date: logDate,
    p_reply: reply,
  })
  if (error) throw new Error(error.message)
}

export function hasRecord(log: MealLog | undefined): boolean {
  if (!log) return false
  return (
    log.weight !== null ||
    !!log.memo ||
    MEAL_TYPES.some(({ key }) => log[key] || log[`${key}_photo_url`])
  )
}
