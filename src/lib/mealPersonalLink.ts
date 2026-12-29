// お客様ごとの専用リンク(/meal#u=名前-合言葉)。
// 記録はnameだけで引けるため、推測できない合言葉をnameに付けて、他人に見られないようにする。
// 「#」より後ろはサーバーに送られないので、アクセスログにも残らない。

// 32文字(l・o・0・1は見間違えやすいので使わない)
const CODE_CHARS = 'abcdefghijkmnpqrstuvwxyz23456789'
const CODE_LENGTH = 10
const PERSONAL_NAME_PATTERN = new RegExp(`^(.+)-[${CODE_CHARS}]{${CODE_LENGTH}}$`)
const HASH_PREFIX = '#u='

export function createPersonalMealName(displayName: string): string {
  const bytes = crypto.getRandomValues(new Uint8Array(CODE_LENGTH))
  const code = Array.from(bytes, (byte) => CODE_CHARS[byte % CODE_CHARS.length]).join('')
  return `${displayName.trim()}-${code}`
}

export function isPersonalMealName(name: string): boolean {
  return PERSONAL_NAME_PATTERN.test(name)
}

// 合言葉を除いた、画面に出す名前
export function getMealDisplayName(name: string): string {
  return name.match(PERSONAL_NAME_PATTERN)?.[1] ?? name
}

export function buildPersonalMealUrl(name: string): string {
  return `${window.location.origin}/meal${HASH_PREFIX}${encodeURIComponent(name)}`
}

// 専用リンクでなければnull。途中で切れているなど、正しくないリンクは'invalid'
export function readPersonalMealName(hash: string): string | 'invalid' | null {
  if (!hash.startsWith(HASH_PREFIX)) return null
  try {
    const name = decodeURIComponent(hash.slice(HASH_PREFIX.length))
    return isPersonalMealName(name) ? name : 'invalid'
  } catch {
    return 'invalid'
  }
}
