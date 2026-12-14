"""/aircon/ 業務用エアコン分解洗浄(機種別料金)ページ"""
from config import PRICES, AIRCON_TYPES
from content_common import WORKS
from parts import section, prose, strength, table, faq_details, faq_jsonld, cta_banner, works_grid, flow_section

CTA_LABEL = "無料見積もり・現地調査はこちら"

# 写真がまだない機種用の線画(実物写真が届いたら config.py の img に差し替え)
_G = 'fill="none" stroke="#1f3d2e" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
SVG = {
    "cassette4": f'<line x1="10" y1="30" x2="150" y2="30" {_G} opacity=".35"/><rect x="40" y="30" width="80" height="12" {_G}/><rect x="40" y="42" width="80" height="52" {_G}/><rect x="60" y="54" width="40" height="28" {_G}/><path d="M64 60h32M64 66h32M64 72h32M64 78h32" {_G} opacity=".5"/><path d="M48 50v36M112 50v36M50 48h60M50 88h60" {_G} opacity=".6"/>',
    "cassette2": f'<line x1="10" y1="30" x2="150" y2="30" {_G} opacity=".35"/><rect x="25" y="30" width="110" height="12" {_G}/><rect x="25" y="42" width="110" height="34" {_G}/><path d="M33 50h94M33 68h94" {_G}/><path d="M45 56h70M45 62h70" {_G} opacity=".45"/>',
    "cassette1": f'<line x1="10" y1="30" x2="150" y2="30" {_G} opacity=".35"/><rect x="25" y="30" width="110" height="12" {_G}/><rect x="25" y="42" width="110" height="34" {_G}/><path d="M33 68h94" {_G}/><path d="M40 50h80M40 56h80M40 62h80" {_G} opacity=".45"/>',
    "ceiling": f'<line x1="10" y1="22" x2="150" y2="22" {_G} opacity=".35"/><path d="M40 22v10M120 22v10" {_G} opacity=".5"/><path d="M20 32h120v34q0 10-10 10H30q-10 0-10-10z" {_G}/><path d="M30 70h100" {_G}/><path d="M30 44h100M30 52h100" {_G} opacity=".45"/>',
    "wall": f'<line x1="22" y1="12" x2="22" y2="98" {_G} opacity=".35"/><path d="M22 34h110q8 0 8 8v22q0 8-8 8H22z" {_G}/><path d="M30 64h100" {_G}/><path d="M40 44h80" {_G} opacity=".45"/><circle cx="124" cy="44" r="2" fill="#1f3d2e"/>',
    "floor": f'<line x1="10" y1="98" x2="150" y2="98" {_G} opacity=".35"/><rect x="55" y="14" width="50" height="84" rx="3" {_G}/><path d="M62 24h36M62 30h36M62 36h36" {_G}/><path d="M62 60h36M62 66h36M62 72h36M62 78h36" {_G} opacity=".45"/>',
    "other": f'<rect x="30" y="8" width="100" height="26" {_G} stroke-dasharray="5 4" opacity=".55"/><line x1="10" y1="50" x2="150" y2="50" {_G} opacity=".35"/><path d="M45 34v16M115 34v16" {_G} stroke-dasharray="4 3" opacity=".55"/><rect x="32" y="50" width="34" height="8" {_G}/><rect x="96" y="50" width="34" height="8" {_G}/><path d="M38 54h22M102 54h22" {_G} opacity=".5"/><path d="M49 62v14M44 70l5 6 5-6" {_G} opacity=".5"/>',
}


def _yen(v):
    return f'{v}<small>円</small>' if v else None


def type_card(i, t):
    if t["img"]:
        ph = f'<img src="@@/assets/img/{t["img"]}.webp" alt="{t["alt"]}" loading="lazy" decoding="async">'
        ph_cls = "ac-type-ph"
    else:
        ph = (f'<svg viewBox="0 0 160 110" role="img" aria-label="{t["name"]}のイメージ図">{SVG[t["key"]]}</svg>' +
              ('' if t["key"] == "other" else '<span class="ac-type-ph-note">写真準備中</span>'))
        ph_cls = "ac-type-ph is-illust"
    if t["tax_in"]:
        def row(label, tin, tex, main=False):
            sub = f'<span class="ac-ex">税抜 {tex}円</span>' if tex else ""
            return (f'<div class="ac-p{" main" if main else ""}"><dt>{label}</dt>'
                    f'<dd>{_yen(tin)}<small>〜/台(税込)</small>{sub}</dd></div>')
        rows = [row("通常タイプ", t["tax_in"], t["tax_ex"], True)]
        if t["clean_in"]:
            rows.append(row("お掃除機能付き", t["clean_in"], t["clean_ex"], True))
        price = '<div class="ac-type-price"><dl>' + "".join(rows) + '</dl></div>'
    else:
        price = ('<div class="ac-type-price is-tbd"><dl><div class="ac-p main"><dt>参考価格(税込・税抜)</dt>'
                 '<dd>お見積もり</dd></div></dl>'
                 '<p class="ac-tbd-note">料金は掲載準備中です。機種・台数をお知らせいただければご案内します。</p></div>')
    note = f'<p><b>注意事項</b>{t["note"]}</p>' if t["note"] else ""
    return f'''        <article class="ac-type reveal" id="type-{t["key"]}">
          <div class="{ph_cls}">{ph}</div>
          <div class="ac-type-body">
            <span class="ac-type-no">TYPE {i:02d}</span>
            <h3>{t["name"]}</h3>
            <p class="ac-type-desc">{t["desc"]}</p>
          </div>
          {price}
          <div class="ac-type-detail">
            <p><b>作業内容</b>{t["work"]}</p>
            {note}
          </div>
        </article>'''


def build_aircon(write_page, sub_hero, service_node, specialty_area_block, related):
    path = "aircon/"
    faqs = [
        ("診療時間中に作業することはありますか？", "原則として、休診日・診療終了後・夜間に作業します。関東で多院展開する美容クリニック様でも、診療時間外に作業しています。"),
        ("エアコンの機種が分からないのですが。", "設置されているエアコンの写真(吹出口の向きが分かるもの)をお送りいただければ、こちらで機種を確認してお見積もりします。メーカーや型番が分からなくても問題ありません。"),
        ("お掃除機能付きや自動昇降パネル付きのエアコンも洗浄できますか？", "対応しています。お掃除機能付きは部品が多く分解に時間がかかるため、通常タイプとは別の料金です(機種別料金をご覧ください)。自動昇降パネル付きなどは機種を確認してお見積もりします。"),
        ("料金が「お見積もり」になっている機種は対応していますか？", "ご相談いただけます。機種や設置状況によって作業内容が変わるため、現在は個別にお見積もりでご案内しています。"),
        ("何台からお願いできますか？", "1台からお受けしています。台数が多い場合や複数院のご依頼は、作業条件をうかがったうえでご相談させてください。"),
        ("複数の院をまとめて依頼できますか？", "できます。関東の複数院を、窓口ひとつでまとめてご依頼いただけます。院ごとの日程調整や作業報告もこちらで行います。"),
        ("エアコン洗浄は、どのくらいの頻度で行うのがよいですか？", "使用状況や設置場所によって異なります。待合室など長時間運転するエアコンは汚れがたまりやすいため、作業時に内部の状態を見て、次回の目安をお伝えします。"),
        ("作業中、院内が汚れることはありませんか？", "床・壁・医療機器・什器などを養生してから作業します。作業後は周辺を清掃してお引き渡しします。"),
    ]
    cards = "\n".join(type_card(i, t) for i, t in enumerate(AIRCON_TYPES, 1))
    sum_rows = []
    for t in AIRCON_TYPES:
        def yen2(tin, tex):
            if not tin:
                return "お見積もり"
            return f'{tin}円〜<br><small>(税抜 {tex}円)</small>' if tex else f'{tin}円〜'
        sum_rows.append((f'<a href="#type-{t["key"]}">{t["name"]}</a>',
                         yen2(t["tax_in"], t["tax_ex"]),
                         "—" if t["key"] == "ceiling" else yen2(t["clean_in"], t["clean_ex"])))
    cta_btn = f'      <div class="menu-cta"><a class="btn" href="@@/contact/">{CTA_LABEL}</a></div>'

    # 1. 機種別料金
    body = section("PRICE BY TYPE", "エアコンの機種別料金。", f'''      <div class="ac-type-list">
{cards}
      </div>
      <h3 class="ac-sum-h">料金一覧(1台あたり)</h3>
      {table(["機種", "通常タイプ(税込)", "お掃除機能付き(税込)"], sum_rows)}
      <p class="ac-fine">※ 表示は参考価格です。台数・設置状況(天井の高さ・作業スペース・汚れの程度)により変わる場合があり、正式な金額は現地調査またはお写真の確認後にお見積もりでご案内します。<br>※ 自動昇降パネル付きなどの機種は別料金(お見積もり)になります。<br>※ 複数台・複数院のご依頼は、台数や作業条件をうかがったうえで現地でご相談させてください。<br>※「お見積もり」の機種も対応をご相談いただけます。</p>
{cta_btn}''',
                   desc="クリニックに多い業務用エアコンの機種ごとに、写真・特徴・参考価格をまとめました。吹出口の向きと設置のしかたで、おおよその機種が分かります。",
                   sid="price")

    # 2. オプション・追加料金
    opt_rows = [("エアコンフィルター清掃のみ", PRICES["filter"], "分解洗浄なし・フィルターの取り外し洗浄")]
    opt_rows += [(n, p, s or "—") for n, p, s in PRICES["aircon_options"]]
    opt_rows += [
        ("夜間・休日の施工", "ご相談ください", "診療時間外の作業が基本です。条件はお見積もり時にご案内します"),
        ("自動昇降パネル付きなど", "別料金(お見積もり)", "お掃除機能付きの料金は機種別料金をご覧ください"),
        ("高所作業", "お見積もり", "吹き抜け・高天井など脚立で届かない場合"),
        ("特殊な設置環境", "お見積もり", "点検口が狭い・天井裏作業・機器が密集している場合など"),
    ]
    body += section("OPTION", "オプション・追加料金。",
                    f'''      <div class="prose" id="filter">
        {table(["内容", "料金(税込)", "備考"], opt_rows)}
        <p style="font-size:13px;">追加料金が発生する場合は、必ず作業前のお見積もりでお伝えします。作業後に料金が増えることはありません。</p>
      </div>''', band=True)

    # 3. 標準作業内容
    steps = [
        ("養生", "床・壁・医療機器・什器を保護し、洗浄水が飛び散らないようにします。"),
        ("分解", "パネル・フィルター・ドレンパンなど、取り外せる部品を外します。"),
        ("フィルター洗浄", "ほこりがたまったフィルターを洗浄します。"),
        ("熱交換器洗浄", "においやカビの原因になりやすい熱交換器(フィン)を高圧洗浄します。"),
        ("ドレンパン洗浄", "結露水がたまり、汚れやぬめりが出やすい受け皿を洗浄します。"),
        ("ファン洗浄", "風を送り出す送風ファンの汚れを落とします。"),
        ("外装パネル洗浄", "吹出口まわりのパネル・ルーバーを洗浄し、拭き上げます。"),
        ("組み立て・動作確認", "元どおりに組み立て、運転・排水を確認してからお引き渡しします。"),
    ]
    st = "\n".join(f'          <li><span class="ac-step-no">{i:02d}</span><div><h3>{h}</h3><p>{p}</p></div></li>' for i, (h, p) in enumerate(steps, 1))
    body += section("WORK", "分解洗浄の標準作業内容。", f'''      <ol class="ac-steps reveal">
{st}
      </ol>
      <p class="ac-fine">※ 機種・設置状況により、分解できる範囲や作業内容が異なる場合があります。事前にご説明します。<br>※ 作業後は、作業前後の写真をまとめた作業報告書をお渡しします。</p>''',
                    desc="待合室や診察室の業務用エアコンは、長時間の運転で内部にほこりやカビがたまります。表面だけでなく、分解して内部まで洗浄します。")

    # 4. クリニック向け
    body += section("FOR CLINICS", "クリニックのエアコン洗浄を、まとめてお任せください。", strength([
        ("people", "美容クリニック", "施術室・カウンセリングルーム・待合室など台数が多い院も、診療時間外にまとめて作業します。関東で多院展開する美容クリニック様の全院を担当しています。"),
        ("shield", "歯科医院", "ユニットまわりや受付の医療機器・什器を養生してから作業します。休診日や診療終了後の作業に対応します。"),
        ("check", "医療クリニック", "内科・眼科・脳神経外科などの医院で、待合室・診察室の業務用エアコンを洗浄しています。"),
        ("moon", "診療時間外・夜間に作業", "診療に影響しないよう、休診日・診療終了後・夜間に作業します。"),
        ("layers", "1台から複数院まで", "1台からご依頼いただけます。複数台・複数院の一括発注、院ごとの日程調整もお任せください。"),
        ("clock", "床清掃とあわせて定期的に", "エアコン洗浄と床洗浄・カーペット洗浄を同じ日にまとめることもできます。"),
    ]) + '''
      <div class="prose" style="margin-top:28px;">
        <p>エアコン洗浄を一度きりで終わらせず、床の<a href="@@/teiki/">定期清掃</a>とあわせて年間の計画に組み込むこともできます。美容クリニックのご依頼については<a href="@@/specialty/beauty-clinic/">美容クリニックの清掃</a>、歯科医院については<a href="@@/specialty/dental/">歯科医院の清掃</a>のページもご覧ください。</p>
      </div>''', band=True)

    # 5. 施工事例
    body += section("WORKS", "業務用エアコン洗浄の施工事例。",
                    works_grid([WORKS[k] for k in ["mito_drain", "mito_hex2", "mito_hex", "azabu_drain", "mito_1way",
                                                   "azabu_work", "beauty_aircon", "office_drain", "office_hex"]]),
                    desc="実際に作業したクリニックの作業風景と、洗浄前・洗浄後の写真です。")
    body += flow_section(band=True, cta=False)
    body += section("FAQ", "業務用エアコン洗浄のよくあるご質問。", faq_details(faqs))
    body += specialty_area_block("業務用エアコン洗浄")
    body += related(path)
    body += cta_banner(h2="エアコンの台数・機種をお知らせください。",
                       p="写真を送っていただくだけでも、機種を確認してお見積もりします。現地調査・お見積もりは無料です。床清掃とあわせたご相談もお気軽にどうぞ。",
                       label=CTA_LABEL)

    offers = []
    for t in AIRCON_TYPES:
        if t["tax_in"]:
            offers.append({"@type": "Offer", "name": f'{t["name"]} 分解洗浄(1台)',
                           "priceSpecification": {"@type": "UnitPriceSpecification", "price": t["tax_in"].replace(",", ""),
                                                  "priceCurrency": "JPY", "valueAddedTaxIncluded": True, "unitText": "台"}})
        if t["clean_in"]:
            offers.append({"@type": "Offer", "name": f'{t["name"]} お掃除機能付き 分解洗浄(1台)',
                           "priceSpecification": {"@type": "UnitPriceSpecification", "price": t["clean_in"].replace(",", ""),
                                                  "priceCurrency": "JPY", "valueAddedTaxIncluded": True, "unitText": "台"}})
    write_page(path,
               "クリニックのエアコン洗浄 料金｜業務用エアコン分解洗浄を機種別に掲載｜東京・埼玉 留福美装",
               "美容クリニック・歯科医院・医院の業務用エアコン洗浄。天井カセット型4方向33,000円〜・1方向27,500円〜/台(税込)など、機種別の写真と参考価格を掲載。診療時間外・夜間に作業し、1台から複数院の一括対応まで。東京都・埼玉県。",
               body, crumbs=[("業務用エアコン洗浄(機種別料金)", None)],
               graph=[service_node("クリニックの業務用エアコン分解洗浄", "美容クリニック・歯科医院・医院の業務用エアコン(天井カセット型・天井吊り型など)の分解洗浄", path, "業務用エアコン洗浄", offers=offers),
                      faq_jsonld(faqs)],
               hero=sub_hero("AIR CONDITIONER", "クリニックの<br>エアコン洗浄",
                             "美容クリニック・歯科医院・医院の業務用エアコンを分解洗浄。機種別の写真と料金をまとめました。診療時間外に作業し、1台から複数院まで対応します。",
                             img="beauty-clinic-aircon-cleaning-01", alt="クリニックの天井カセット型エアコンを分解洗浄する作業風景",
                             actions=[("#price", "機種別の料金を見る", ""), ("@@/contact/", CTA_LABEL, " outline")]),
               priority="0.8")
