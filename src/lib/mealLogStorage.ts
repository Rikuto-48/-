const STORAGE_KEY = 'ikuma_meal_log_name'

// 初回入力した名前をlocalStorageに保存し、次回以降のフォームに自動入力する
export function getSavedMealLogName(): string {
  try {
    return localStorage.getItem(STORAGE_KEY) ?? ''
  } catch {
    return ''
  }
}

export function saveMealLogName(name: string) {
  try {
    localStorage.setItem(STORAGE_KEY, name)
  } catch {
    // localStorageが使えない環境(プライベートブラウズ等)では何もしない
  }
}

const SEEN_COMMENTS_KEY = 'ikuma_meal_seen_comments'

// 読んだコメントの控え。新しいコメントのお知らせを出すために使う
export function getSeenComments(name: string): string[] {
  try {
    const saved = JSON.parse(localStorage.getItem(SEEN_COMMENTS_KEY) ?? 'null')
    return saved?.name === name && Array.isArray(saved.comments) ? saved.comments : []
  } catch {
    return []
  }
}

export function saveSeenComments(name: string, comments: string[]) {
  try {
    localStorage.setItem(SEEN_COMMENTS_KEY, JSON.stringify({ name, comments }))
  } catch {
    // 保存できなくても、次に開いたときにもう一度お知らせが出るだけ
  }
}
