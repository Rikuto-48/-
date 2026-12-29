import { useEffect } from 'react'
import { Link } from 'react-router-dom'
import { LEGAL_NOTICE } from '../data/legalNotice'

const PAGE_TITLE = '特定商取引法に基づく表記'

function LegalNoticePage() {
  useEffect(() => {
    const previousTitle = document.title
    document.title = `${PAGE_TITLE}|イクマ`
    window.scrollTo(0, 0)
    return () => {
      document.title = previousTitle
    }
  }, [])

  return (
    <main className="lp">
      <section className="lp-legal">
        <h1 className="lp-legal-title">{PAGE_TITLE}</h1>
        <dl className="lp-legal-list">
          {LEGAL_NOTICE.map(({ label, lines }) => (
            <div key={label} className="lp-legal-row">
              <dt>{label}</dt>
              {lines.map((line) => (
                <dd key={line}>{line}</dd>
              ))}
            </div>
          ))}
        </dl>
        <Link className="lp-legal-link" to="/">
          トップページへ戻る
        </Link>
      </section>
    </main>
  )
}

export default LegalNoticePage
