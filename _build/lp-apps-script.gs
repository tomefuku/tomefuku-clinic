/**
 * 留福美装 クリニックLP チャット問い合わせ受付
 * - 回答をスプレッドシートに1行ずつ保存
 * - 整理した内容を通知メールで送信
 * - 問い合わせた方へ、チャットの回答内容の控えを自動送信
 *
 * 設置手順
 * 1. script.google.com で「新しいプロジェクト」を作成（スプレッドシートの「拡張機能」→「Apps Script」からでも可）
 * 2. このコードを貼り付けて保存（保存先のスプレッドシートは初回に自動で作成されます）
 * 3. 「デプロイ」→「新しいデプロイ」→ 種類「ウェブアプリ」
 *    実行するユーザー: 自分 ／ アクセスできるユーザー: 全員
 * 4. 表示されたURL（https://script.google.com/macros/s/…/exec）を
 *    LPの CONFIG.endpoint に貼り付ける
 */

const NOTIFY_TO = 'tomefuku.777@gmail.com'; // 通知先（留福美装）
const AUTO_REPLY = true;                    // お客様へ回答内容の控えを送る
const SHEET_NAME = 'LP問い合わせ';

const FIELDS = [
  ['受付日時', 'time'],
  ['会社名・クリニック名', 'company'],
  ['ご担当者名', 'name'],
  ['電話番号', 'tel'],
  ['メールアドレス', 'email'],
  ['所在地', 'address'],
  ['ご希望のサービス', 'service'],
  ['店舗数', 'clinics'],
  ['エアコン台数', 'units'],
  ['清掃規模', 'scale'],
  ['現在の状況', 'status'],
  ['希望時期', 'timing'],
  ['その他ご相談内容', 'message'],
  ['流入元URL', 'source'],
  ['広告パラメータ', 'utm'],
  ['入口', 'entry']
];

function doPost(e) {
  const p = e && e.parameter ? e.parameter : {};
  const clean = v => String(v || '').replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, '').slice(0, 2000).trim();
  const d = {};
  FIELDS.forEach(([, k]) => (d[k] = clean(p[k])));
  d.time = Utilities.formatDate(new Date(), 'Asia/Tokyo', 'yyyy/MM/dd HH:mm');

  // 最低限の検証（必須項目・メール形式）
  if (!d.company || !d.name || !d.tel || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(d.email)) return out('invalid');
  if (p.website) return out('ok'); // ボット対策（空欄の隠し項目に入力があれば破棄）

  // 連投対策：同じメールアドレスからの送信は60秒に1回まで
  const cache = CacheService.getScriptCache();
  const key = 'm_' + Utilities.base64EncodeWebSafe(d.email).slice(0, 200);
  if (cache.get(key)) return out('ok');
  cache.put(key, '1', 60);

  // スプレッドシートへ保存（数式として解釈されないよう先頭記号を無害化）
  const ss = getBook();
  const sh = ss.getSheetByName(SHEET_NAME) || ss.insertSheet(SHEET_NAME);
  if (sh.getLastRow() === 0) sh.appendRow(FIELDS.map(f => f[0]));
  sh.appendRow(FIELDS.map(([, k]) => (/^[=+\-@]/.test(d[k]) ? "'" + d[k] : d[k])));

  // 通知メール（整理済み）
  const body = [
    'クリニックLPのチャットフォームから、ご相談が届きました。',
    '',
    '■ お客様情報',
    row('会社名・クリニック名', d.company),
    row('ご担当者名', d.name),
    row('電話番号', d.tel),
    row('メールアドレス', d.email),
    row('所在地', d.address || '（未記入）'),
    '',
    '■ ご相談内容',
    row('ご希望のサービス', d.service),
    row('店舗数', d.clinics),
    row('エアコン台数', d.units),
    row('清掃規模', d.scale),
    row('現在の状況', d.status),
    row('希望時期', d.timing),
    '',
    '■ その他ご相談内容',
    d.message || '（未記入）',
    '',
    '――――――――――――――',
    row('受付日時', d.time),
    row('流入元', d.source),
    row('広告パラメータ', d.utm || '（なし）'),
    row('入口', d.entry || '通常')
  ].join('\n');

  MailApp.sendEmail({
    to: NOTIFY_TO,
    replyTo: d.email,
    subject: `【LP問い合わせ】${d.company}／${d.service}／${d.clinics}`,
    body: body,
    name: '留福美装 LP'
  });

  if (AUTO_REPLY) {
    MailApp.sendEmail({
      to: d.email,
      subject: '【留福美装】ご相談内容の控え',
      name: '留福美装',
      replyTo: NOTIFY_TO,
      body: [
        `${d.company}\n${d.name} 様`,
        '',
        'このたびは留福美装にご相談いただき、ありがとうございます。',
        'チャットでご回答いただいた内容を、控えとしてお送りします。',
        '代表の神原が内容を確認し、あらためてご連絡いたします。',
        '',
        '■ ご相談内容',
        row('ご希望のサービス', d.service),
        row('店舗数', d.clinics),
        row('エアコン台数', d.units),
        row('清掃規模', d.scale),
        row('現在の状況', d.status),
        row('希望時期', d.timing),
        '',
        '■ お客様情報',
        row('会社名・クリニック名', d.company),
        row('ご担当者名', d.name),
        row('電話番号', d.tel),
        row('メールアドレス', d.email),
        row('所在地', d.address || '（未記入）'),
        '',
        '■ その他ご相談内容',
        d.message || '（未記入）',
        '',
        '内容に誤りがある場合や追加のご要望は、このメールにそのままご返信ください。',
        'お急ぎの場合は、お電話でもご連絡いただけます。',
        '090-1336-2873',
        '',
        '――――――――――――――',
        '留福美装',
        '〒330-0854 埼玉県さいたま市大宮区桜木町2丁目3番地 大宮西口DOM 2階',
        'https://clinic.tomefuku.jp/'
      ].join('\n')
    });
  }
  return out('ok');
}

/** 保存先のスプレッドシート：初回に自動で作成し、以後は同じものに保存 */
function getBook() {
  const active = SpreadsheetApp.getActiveSpreadsheet && SpreadsheetApp.getActiveSpreadsheet();
  if (active) return active;
  const props = PropertiesService.getScriptProperties();
  const id = props.getProperty('BOOK_ID');
  if (id) return SpreadsheetApp.openById(id);
  const book = SpreadsheetApp.create('LP問い合わせ（自動保存）');
  props.setProperty('BOOK_ID', book.getId());
  return book;
}

function row(label, value) { return `${label}：${value}`; }
function out(s) { return ContentService.createTextOutput(JSON.stringify({ result: s })).setMimeType(ContentService.MimeType.JSON); }

/** 設置後、エディタからこの関数を実行するとテスト送信できます */
function testSend() {
  doPost({ parameter: {
    company: 'テストクリニック', name: 'テスト太郎', tel: '090-0000-0000', email: NOTIFY_TO,
    address: 'さいたま市大宮区', service: '業務用エアコン分解洗浄',
    clinics: '2〜3店舗', units: '6〜10台', scale: '（質問なし）', status: '現在の清掃費用を見直したい',
    timing: '1ヶ月以内', message: 'テスト送信です', source: 'test', utm: '', entry: ''
  }});
}
