"""専門家に見せる質問メモのHTMLを作る。使い方: python3 memo.py 出力先フォルダ"""
import pathlib, sys
Q = [
 ("サービスの種類", "国が決めた「特定継続的役務」の7種類に当たりませんか。",
  "体には触れず、オンラインで筋トレと食事を教えます。エステの「体型を整え、または体重を減ずるための施術」には当たらないと考えています。"),
 ("書面", "契約書面・申込書面・入金のお知らせの3つで足りますか。抜けや、直す文はありますか。",
  "申し込みと同時に契約するときは、契約書面だけを渡す予定です(18条1項ただし書)。"),
 ("途中でやめる人への返金", "第6条の日割り計算で問題ありませんか。",
  "一般の例:180日の契約を30日目でやめると、298,000円 −(298,000円×30÷180)で、約248,300円を返します。手数料はもらいません。"),
 ("連絡が取れない人", "連絡が取れなかった期間の料金も、もらえますか(第8条)。",
  "契約は続け、こちらから定期的に連絡します。やめたいと連絡があった日までを日割りで計算します。"),
 ("カード払い", "カードの分割払いの人が途中でやめたとき、気をつけることはありますか。",
  "Stripeで総額を受け取り、返すときは支払いに使ったカードへ返します。"),
 ("PDFで渡す", "承諾をもらって書面をPDFで渡したいです。次の進め方で足りますか。承諾の控えは、紙でないとだめですか。",
  "説明ページで決められた説明をする → お客様が自分のスマホで見本のPDFを開く → 氏名と「説明を理解した」をLINEで送ってもらう → 控えを渡す → メールでPDFを送り、開けたか確認する(施行規則50条)。"),
 ("PDFの改変と入金のお知らせ", "PDFが書き換えられていないと確認できる方法は、何を使えばいいですか。入金のお知らせもPDFで渡せますか。",
  "費用のかからない方法があれば知りたいです(施行規則48条2項2号)。"),
 ("受け取った日の記録", "お客様が書面を受け取った日の証拠は、どう残せばいいですか。",
  "受け取った日から数えて8日が過ぎてから、サポートを始めます。"),
]
CSS = """@page{size:A4;margin:12mm 15mm}*{box-sizing:border-box}
body{font-family:'IPAPGothic','Hiragino Sans','Yu Gothic',sans-serif;font-size:9.8pt;line-height:1.5;margin:0}
h1{font-size:15pt;margin:0 0 2mm}h2{font-size:11.5pt;margin:3.5mm 0 1mm;border-bottom:1pt solid #000}p{margin:.5mm 0}
table{width:100%;border-collapse:collapse}td,th{border:.6pt solid #000;padding:1mm 2mm;text-align:left;font-weight:normal;vertical-align:top}th{width:30mm;background:#f1f1f1}
.q{break-inside:avoid;margin:1.8mm 0}.q b{font-size:10.3pt}.n{font-size:9pt;color:#333}.a{border:.6pt solid #888;height:12.5mm;padding:.5mm 2mm;font-size:8.5pt;color:#555;margin-top:.8mm}"""
rows = [("サービス", "6ヶ月のオンラインサポート(筋トレと食事の指導)。個人事業。物は売らない"),
 ("料金", "総額298,000円(学生198,000円)。銀行振込かカード"),
 ("契約の流れ", "InstagramのDMで無料相談に誘う → LINE電話で相談 → その電話か、あとで申し込み"),
 ("確認済みのこと", "この流れは「電話勧誘販売」に当たる(2026年12月28日、中国経済産業局 消費経済課に電話で確認)")]
h = '<h1>契約の書面についての質問メモ</h1><p>お客様に渡す前に、確認をお願いしたいです。書面は、特定商取引法と施行規則の条文を見ながら自分たちで作りました。</p>'
h += '<h2>事業の内容</h2><table>' + ''.join(f'<tr><th>{a}</th><td>{b}</td></tr>' for a, b in rows) + '</table><h2>聞きたいこと</h2>'
h += ''.join(f'<div class="q"><b>{i}. {t}:{q}</b><p class="n">{n}</p><div class="a">答え</div></div>' for i, (t, q, n) in enumerate(Q, 1))
h += '<h2>最後に聞くこと</h2><p>□ この書面を、このままお客様に渡していいですか。</p><p>□ 直しと最終確認まで頼むと、いくらかかりますか。</p><p>相談した日:　　　　年　　月　　日　　　相談先・お名前:</p>'
pathlib.Path(sys.argv[1], '4_専門家への質問メモ.html').write_text(f'<!DOCTYPE html><html lang="ja"><meta charset="utf-8"><title>質問メモ</title><style>{CSS}</style><body>{h}</body></html>', encoding='utf-8')
