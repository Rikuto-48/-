import { useEffect, useState } from 'react'
import { getSavedMealLogName, saveMealLogName } from '../lib/mealLogStorage'
import { buildPersonalMealUrl, isPersonalMealName, readPersonalMealName } from '../lib/mealPersonalLink'
import MealApp from '../components/meal-app/MealApp'

// ホーム画面に置いたときの名前とアイコン。このページを開いている間だけ付ける
function addHomeScreenTags(): () => void {
  const previousTitle = document.title
  document.title = 'イクマ食事管理'
  const tags = [
    Object.assign(document.createElement('meta'), { name: 'apple-mobile-web-app-title', content: 'イクマ食事管理' }),
    Object.assign(document.createElement('meta'), { name: 'apple-mobile-web-app-capable', content: 'yes' }),
    Object.assign(document.createElement('meta'), { name: 'mobile-web-app-capable', content: 'yes' }),
    Object.assign(document.createElement('link'), { rel: 'apple-touch-icon', href: '/meal-icon.png' }),
    Object.assign(document.createElement('link'), { rel: 'icon', type: 'image/png', href: '/meal-icon.png' }),
  ]
  document.head.append(...tags)
  return () => {
    document.title = previousTitle
    tags.forEach((tag) => tag.remove())
  }
}

function MealLogPage() {
  const [linkName] = useState(() => readPersonalMealName(window.location.hash))
  const [name] = useState(() =>
    linkName && linkName !== 'invalid' ? linkName : getSavedMealLogName(),
  )

  useEffect(() => addHomeScreenTags(), [])

  useEffect(() => {
    if (linkName !== 'invalid' && isPersonalMealName(name)) {
      saveMealLogName(name)
      // iPhoneはホーム画面から開くと保存した名前を引き継がないため、住所の欄に専用リンクを残しておく
      if (!linkName) window.history.replaceState(window.history.state, '', buildPersonalMealUrl(name))
    }

    // 同じタブで別の専用リンクを開いたとき、前の人の入力が残らないように読み込み直す
    const reload = () => window.location.reload()
    window.addEventListener('hashchange', reload)
    return () => window.removeEventListener('hashchange', reload)
  }, [linkName, name])

  function leavePersonalPage() {
    saveMealLogName('')
    // 前の人の記録が画面に残らないように、リンクの名前を外して読み込み直す
    window.history.replaceState(null, '', window.location.pathname)
    window.location.reload()
  }

  if (linkName === 'invalid') {
    return (
      <main className="lp meal-page meal-page-notice">
        <div className="meal-container">
          <h1 className="meal-title">リンクが正しくありません</h1>
          <p className="meal-lead">
            専用リンクが途中で切れているようです。
            <br />
            LINEに届いたリンクを、もう一度そのまま開いてください。
          </p>
        </div>
      </main>
    )
  }

  // 専用リンクの名前でないと保存も表示もできない(0016のSQL)ため、入力欄を出さずに案内する
  if (!isPersonalMealName(name)) {
    return (
      <main className="lp meal-page meal-page-notice">
        <div className="meal-container">
          <h1 className="meal-title">
            専用リンクから
            <br />
            開いてください
          </h1>
          <p className="meal-lead">
            この記録ページは、
            <br />
            お一人ずつの専用リンクで使います。
            <br />
            LINEに届いたリンクを開いてください。
          </p>
          <p className="meal-lead">
            届いていない方は、イクマのLINEに
            <br />
            「食事管理のリンク」と送ってください。
          </p>
        </div>
      </main>
    )
  }

  return <MealApp name={name} onLeave={leavePersonalPage} />
}

export default MealLogPage
