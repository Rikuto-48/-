"""6ヶ月サポートの書面(契約書面・申込書面・入金のお知らせ)のHTMLを作る。使い方: python3 build.py 出力先フォルダ
できたHTMLをChromiumでA4のPDFにする。条文との対応は ../6month-support-contract-draft.md を参照。"""
import pathlib, sys

CSS = """
@page { size: A4; margin: 13mm 15mm; }
* { box-sizing: border-box; }
body { font-family: 'IPAPGothic','IPAexGothic','Hiragino Sans','Yu Gothic',sans-serif; font-size: 9.5pt; line-height: 1.55; color: #000; margin: 0; }
h1 { font-size: 15pt; text-align: center; margin: 0 0 2mm; font-weight: bold; }
h2 { font-size: 10.5pt; margin: 3.2mm 0 .8mm; break-after: avoid; }
p { margin: .6mm 0; }
ol, ul { margin: .5mm 0; padding-left: 5.5mm; }
section { break-inside: avoid; }
.red { border: 1.2pt solid #d00000; color: #d00000; padding: 1.8mm 3mm; margin: 2mm 0; break-inside: avoid; }
.red h2 { margin-top: 0; }
.read { text-align: center; font-weight: bold; font-size: 11pt; }
table { width: 100%; border-collapse: collapse; margin: 1.5mm 0; }
td, th { border: .6pt solid #000; padding: 1.3mm 2mm; vertical-align: middle; text-align: left; font-weight: normal; }
th { width: 31mm; background: #f1f1f1; }
.w { height: 8.5mm; }
.sm { font-size: 9pt; }
.b { display: inline-block; border-bottom: .6pt solid #000; }
"""

def b(mm): return f'<span class="b" style="width:{mm}mm">&nbsp;</span>'
def date(): return f'{b(13)}年{b(9)}月{b(9)}日'

READ = '<div class="red read">この書面の内容を、十分に読んでください。</div>'

def cooling(kind):
    first = {
        'contract': 'お客様がこの書面を受け取った日(その日より前に申込書面を受け取っている場合は、申込書面を受け取った日)から数えて8日を経過するまでは、お客様は、書面または電磁的記録(LINE、電子メールなど)により、この契約を解除することができます。',
        'apply': 'お客様がこの書面を受け取った日から数えて8日を経過するまでは、お客様は、書面または電磁的記録(LINE、電子メールなど)により、この申込みの撤回、または契約が成立しているときはその契約の解除をすることができます。',
    }[kind]
    w = '契約の解除' if kind == 'contract' else '申込みの撤回または契約の解除'
    return f"""<div class="red"><h2>クーリング・オフについて</h2><ol>
<li>{first}受け取った日を1日目と数えます。</li>
<li>上の1にかかわらず、事業者が{w}に関する事項について事実と違うことを告げたことによりお客様が誤認し、または事業者が威迫したことによりお客様が困惑し、これらによって{w}をしなかった場合は、事業者が交付するクーリング・オフができる旨を記載した書面をお客様が受け取った日から数えて8日を経過するまでは、書面または電磁的記録により{w}をすることができます。</li>
<li>{w}は、お客様がその書面または電磁的記録による通知を発した時に、効力を生じます。</li>
<li>{w}があった場合、事業者は、お客様に損害賠償または違約金の支払いを請求することができません。</li>
<li>{w}があった場合、すでにサービスが提供されていても、事業者は、お客様にその対価その他の金銭の支払いを請求することができません。</li>
<li>{w}があった場合、事業者がこの契約に関連して金銭を受け取っているときは、事業者は、お客様に速やかにその全額を返還します。返金にかかる手数料は事業者が負担します。</li>
<li>{w}をした場合、サービスの提供に伴ってお客様の土地、建物その他の工作物の現状が変更されたときは、お客様は、事業者に、元に戻すために必要な措置を無償で行うよう請求することができます。</li>
</ol><p>通知先:上の「事業者」の住所、または LINE・電子メール {b(75)}</p></div>"""

def parties(day):
    return f"""<table>
<tr class="w"><th>{day}</th><td colspan="3">{date()}</td></tr>
<tr class="w"><th rowspan="2">お客様</th><td colspan="3">氏名</td></tr>
<tr class="w"><td colspan="2">住所</td><td style="width:58mm">電話</td></tr>
<tr class="w"><th rowspan="3">事業者</th><td colspan="3">氏名(本名)<span style="float:right">屋号:イクマ</span></td></tr>
<tr class="w"><td colspan="2">住所</td><td>電話</td></tr>
<tr class="w"><td colspan="3">申込み・契約の締結を担当した者の氏名</td></tr>
</table>"""

SERVICE = """<section><h2>第1条(サービスの種類と内容)</h2>
<p>種類:6ヶ月オンラインサポート(インターネットによる筋力トレーニングと食事管理の指導)</p>
<ol><li>食事管理:毎日の食事記録にコメントを返す(翌日の昼12時まで)</li>
<li>トレーニングメニューの作成</li>
<li>フォームチェック:お客様が送った動画を確認する(24時間以内に返信)</li>
<li>LINEでの質問・相談(24時間以内に返信)</li>
<li>Zoom:月2回・合計12回・1回45分</li></ol>
<p>毎週月曜日は返信の休みとし、上の返信の時間に数えない。</p></section>"""

TERM = f"""<section><h2>第2条(サービスを提供する時期)</h2>
<p>{date()} から {date()} まで(6ヶ月)</p>
<p>開始日は、お客様がこの書面を受け取った日から数えて8日を経過した後とする。</p></section>"""

PRICE = f"""<section><h2>第3条(料金)</h2>
<p>お支払いいただく総額: □ 298,000円(一般)  □ 198,000円(学生)</p>
<p>このほかに、支払いのときの振込手数料、カードの分割払いなどの手数料、通信費、ジムの利用料などは、お客様の負担とする。</p></section>
<section><h2>第4条(支払いの時期と方法)</h2>
<p>次のうち、チェックを付けた方法で支払う。</p>
<p>□ 銀行振込(一括):{date()} までに、総額</p>
<p>□ クレジットカード:{date()} までに、総額(分割払いにする場合の回数と手数料は、カード会社の定めによる)</p>
<p>□ PayPay(一括):{date()} までに、総額</p>
<p>□ 銀行振込(2回払い。カードを使えない方):1回目は開始前の {date()} まで<br> 2回目は開始1ヶ月後の {date()} まで<br> 各回の金額: □ 149,000円(一般)  □ 99,000円(学生)</p>
<p>カードとPayPayは、事業者が送る支払いページから支払う。</p>
<p>銀行の振込先:{b(140)}</p></section>"""

RULES = """<section><h2>第5条(Zoomの日程変更)</h2>
<p>前日までに連絡があれば、同じ月の中で変更できる。当日に連絡がない欠席は、1回分として数える。</p></section>
<section><h2>第6条(途中でやめる場合)</h2>
<ol><li>お客様は、クーリング・オフの期間が過ぎた後も、いつでもLINEで連絡して、この契約を解除できる。</li>
<li>解除の手数料や違約金はかからない。</li>
<li>事業者は、次の金額をお返しする(1円未満は切り上げる)。<br>
返金額 = 支払い済みの金額 −(総額 × 開始日から解除の連絡があった日までの日数 ÷ 契約期間の全日数)</li>
<li>2回払いの2回目が未払いで、使った分のほうが支払い済みの金額より多い場合、お客様はその差額を支払う。</li>
<li>開始日より前の解除は、支払い済みの全額をお返しする。</li>
<li>返金は、解除の連絡から14日以内に行う。銀行振込の場合はお客様の指定する口座へ振り込み、カードとPayPayの場合は支払いに使った方法へ返金の手続きをする。返金にかかる手数料は事業者が負担する。</li>
<li>事業者の責任で契約が解除された場合は、この条にかかわらず、民法その他の法令の定めに従う。</li></ol></section>
<section><h2>第7条(休止)</h2>
<p>ケガや病気のときは、最大1ヶ月まで休止し、その分だけ期間を延ばせる。休止した日は、第6条の日数に数えない。</p></section>
<section><h2>第8条(連絡が取れない場合)</h2>
<p>お客様と連絡が取れない場合も、契約は契約期間の終わりまで続く。その間、事業者はサポートできる状態を保ち、定期的に連絡する。お客様から解除の連絡があった場合は、連絡があった日を基準に第6条で返金する。</p></section>
<section><h2>第9条(健康について)</h2>
<ol><li>このサービスは医療行為ではない。持病がある方、通院中の方、ケガをしている方は、始める前に医師に相談する。</li>
<li>お客様は、持病・ケガ・食物アレルギーがあれば、始める前に事業者へ伝える。</li>
<li>体の変わり方には個人差があり、体重や見た目の結果を保証するものではない。</li></ol></section>
<section><h2>第10条(個人情報)</h2>
<p>お客様の記録・写真・動画は、サポートのためだけに使う。SNSなどに載せる場合は、事前にお客様の許可を取る。</p></section>"""

RECEIPT = f"""<section><h2>受け取りの確認</h2>
<table><tr class="w"><th>受け取った日</th><td>{date()}</td><th>お客様の署名</th><td style="width:50mm"></td></tr></table>
<p class="sm">同じものを2通作り、お客様と事業者が1通ずつ保管する。</p></section>"""

def page(title, body):
    return f'<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>{title}</title><style>{CSS}</style></head><body>{body}</body></html>'

contract = page('契約書面', '<h1>契約書面(6ヶ月オンラインサポート)</h1>' + READ + parties('契約した日') + cooling('contract')
                + SERVICE + TERM + PRICE + RULES + RECEIPT)
apply_ = page('申込書面', '<h1>申込書面(6ヶ月オンラインサポート)</h1>' + READ + parties('申し込んだ日') + cooling('apply')
              + '<p>お客様からの申込みの内容は、次のとおりです。</p>' + SERVICE + TERM + PRICE + RULES + RECEIPT)
notice = page('入金のお知らせ', f"""<h1>入金と承諾のお知らせ</h1>
<p style="text-align:right">{date()}</p><p style="margin:4mm 0">{b(60)} 様</p>
<p>お支払いいただき、ありがとうございます。次のとおり、入金を確認しました。</p>
<table><tr class="w"><th style="width:52mm">申込みの承諾</th><td>□ お申込みを承諾します<br>□ お申込みは、{date()} にすでに承諾し、お知らせしています</td></tr>
<tr class="w"><th>サービスの種類</th><td>6ヶ月オンラインサポート(インターネットによる筋力トレーニングと食事管理の指導)</td></tr>
<tr class="w"><th>受け取った金額</th><td>{b(40)}円</td></tr>
<tr class="w"><th>受け取った日</th><td>{date()}</td></tr>
<tr class="w"><th>これまでに受け取った金額の合計</th><td>{b(40)}円</td></tr>
<tr class="w"><th>サービスを提供する時期</th><td>{date()} から {date()} まで</td></tr></table>
<h2>事業者</h2><table><tr class="w"><th>氏名(本名)</th><td></td></tr><tr class="w"><th>住所</th><td></td></tr><tr class="w"><th>電話番号</th><td></td></tr></table>""")

out = pathlib.Path(sys.argv[1])
for n, h in (('1_契約書面', contract), ('2_申込書面', apply_), ('3_入金のお知らせ', notice)):
    (out / f'{n}.html').write_text(h, encoding='utf-8')
