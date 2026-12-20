// Don't Call Me! Story prototype, chapter 1 "Payday": the content and the chapter's script.
// Every text is L("English", "한국어"). Voiced lines are the call definitions in CALLS(): tools/lines.mjs
// collects them for tools/voices.py. Names are placeholders; the portraits are the game's, until the
// team's pixel art arrives.

export let lang = "en";
export const setLang = l => { lang = l; };
export const L = (en, ko) => (lang === "ko" ? ko : en);

/** The day's six beats, for the path line. */
export const BEATS = () => [
  { time: "06:40", label: L("Home", "집") },
  { time: "09:10", label: L("The plant", "공장") },
  { time: "12:30", label: L("Break room", "휴게실") },
  { time: "16:50", label: L("A call", "전화") },
  { time: "19:00", label: L("Bus", "버스") },
  { time: "23:40", label: L("Night", "밤") },
];

/** Who speaks in the scenes. */
export const CAST = () => ({
  doyun: { name: L("Doyun", "도윤"), art: "cafe" },
  mom: { name: L("Mom", "엄마"), art: "mom" },
  siwoo: { name: L("Siwoo", "시우"), art: "minjun" },
  arin: { name: L("Arin", "아린"), art: "buyer" },
  taemin: { name: L("Taemin", "태민"), art: "hyunwoo" },
  oh: { name: L("Manager Oh", "오 반장"), art: "landlord" },
  seo: { name: L("Ms. Seo", "서 상담사"), art: "dental" },
  gu: { name: L("Mr. Gu", "구 실장"), art: "unknown" },
  tv: { name: L("TV news", "TV 뉴스"), art: null },
  note: { name: L("The envelope", "봉투"), art: null },
});

export const NUM = {
  mom: "010-4127-5593", siwoo: "010-8841-2207", arin: "010-6620-1738", taemin: "010-3318-9045",
  oh: "010-2290-4416", seo: "010-7713-2084", gu: "010-9054-0071", bank: "1599-0000",
  station: "02-2107-4300", ryu: "02-2107-4351", loanScam: "070-4821-3307", fakeCop: "070-9935-1162",
  police: "112", fss: "1332",
};

// Voice ids: not macOS voices; tools/voices.py says each with a `say` voice until it gets an ElevenLabs one.
const V = {
  adviser: () => L("Story: loan adviser", "Story: loan adviser (ko)"),
  adviserReal: () => L("Story: bank adviser", "Story: bank adviser (ko)"),
  ryu: () => L("Story: detective", "Story: detective (ko)"),
  fakeCop: () => L("Story: fake detective", "Story: fake detective (ko)"),
  bank: () => L("Story: bank agent", "Story: bank agent (ko)"),
  police: () => L("Story: police 112", "Story: police 112 (ko)"),
  fss: () => L("Story: FSS 1332", "Story: FSS 1332 (ko)"),
  mom: () => L("Story: mom", "Story: mom (ko)"),
  siwoo: () => L("Story: siwoo", "Story: siwoo (ko)"),
  arin: () => L("Story: arin", "Story: arin (ko)"),
  network: () => L("Story: network message", "Story: network message (ko)"),
};

/** What the phone holds when the day starts. */
export const PHONE = () => ({
  contacts: [
    { key: "mom", name: L("Mom", "엄마"), number: NUM.mom, art: "mom" },
    { key: "siwoo", name: L("Siwoo", "시우"), number: NUM.siwoo, art: "minjun", memo: L("Little brother", "남동생") },
    { key: "arin", name: L("Arin", "아린"), number: NUM.arin, art: "buyer", memo: L("Two years on 3 Dec", "12월 3일 2주년") },
    { key: "taemin", name: L("Taemin", "태민"), number: NUM.taemin, art: "hyunwoo", memo: L("College friend · intern at work", "대학 동기 · 회사 인턴") },
    { key: "oh", name: L("Manager Oh", "오 반장님"), number: NUM.oh, art: "landlord", memo: L("Line 2", "2라인") },
    { key: "seo", name: L("Ms. Seo (debt counselor)", "서 상담사 (채무 상담)"), number: NUM.seo, art: "dental" },
    { key: "gu", name: L("Mr. Gu", "구 실장"), number: NUM.gu, art: "unknown", memo: L("Dad's lenders", "아버지 빚") },
    { key: "bank", name: L("Nuri Bank", "누리은행"), number: NUM.bank, art: "branch" },
  ],
  chats: {
    mom: { name: L("Mom", "엄마"), art: "mom", msgs: [
      { who: "them", time: L("Yesterday 21:40", "어제 21:40"), text: L("The doctor says the heart medicine has to change. The new one is 180,000 won a month. Don't worry, I'll manage.", "의사 선생님이 심장약을 바꿔야 한대. 새 약은 한 달에 18만 원이래. 걱정 마, 엄마가 알아서 할게.") },
      { who: "me", time: L("Yesterday 21:52", "어제 21:52"), text: L("I'll pay for it. Don't skip it.", "제가 낼게요. 빼먹지 마세요.") },
    ] },
    arin: { name: L("Arin", "아린"), art: "buyer", msgs: [
      { who: "them", time: L("Yesterday 23:10", "어제 23:10"), text: L("Two years on the 3rd!! Can we do something nice this weekend? Nothing big.", "3일이면 2주년이야!! 이번 주말에 좋은 데 가자. 거창한 거 말고.") },
      { who: "me", time: L("Yesterday 23:14", "어제 23:14"), text: L("Anything you want.", "너 하고 싶은 거 다 해.") },
    ] },
    taemin: { name: L("Taemin", "태민"), art: "hyunwoo", msgs: [
      { who: "them", time: L("Wed 22:05", "수 22:05"), text: L("Heard the shift lead news is this week. Congrats in advance, boss.", "조장 발표 이번 주라며. 미리 축하한다, 보스.") },
    ] },
    gu: { name: L("Mr. Gu", "구 실장"), art: "unknown", msgs: [
      { who: "them", time: L("Wed 18:30", "수 18:30"), text: L("Payday is Friday. 2,000,000 by Sunday. You know what happens if not.", "금요일 월급날이지. 일요일까지 200만. 안 되면 어떻게 되는지 알지.") },
    ] },
    seo: { name: L("Ms. Seo", "서 상담사"), art: "dental", msgs: [
      { who: "them", time: L("Tue 15:12", "화 15:12"), text: L("Mr. Han, I spoke to your father's lenders. They'll accept smaller payments as long as you keep to Sunday. Hang in there.", "한도윤 님, 아버님 채권자들과 얘기해 봤어요. 일요일 약속만 지키면 분할 상환도 받아 준대요. 힘내세요.") },
    ] },
  },
  bank: {
    balance: 190000,
    tx: [
      { when: L("1 Dec", "12월 1일"), what: L("Rent", "월세"), amount: -450000 },
      { when: L("28 Nov", "11월 28일"), what: L("Mr. Gu", "구 실장"), amount: -1000000 },
      { when: L("27 Nov", "11월 27일"), what: L("Pharmacy", "약국"), amount: -62000 },
    ],
    inbox: [],
  },
});

/** What the CheckFirst app knows about numbers and accounts. */
export const CHECK = () => ({
  [NUM.bank]: { kind: "number", owner: L("Nuri Bank", "누리은행"), note: L("Main customer line", "대표 고객센터"), reports: 0 },
  [NUM.loanScam]: { kind: "number", owner: L("Unregistered", "미등록"), note: L("Internet phone, registered 3 days ago", "인터넷전화 · 3일 전 개통"), reports: 4, said: L("\"Nuri Bank loans, refinancing\"", "\"누리은행 대출, 대환\"") },
  [NUM.ryu]: { kind: "number", owner: L("Guro Police Station", "구로경찰서"), note: L("Financial crimes team, direct line", "지능범죄수사팀 직통"), reports: 0 },
  [NUM.station]: { kind: "number", owner: L("Guro Police Station", "구로경찰서"), note: L("Main line", "대표번호"), reports: 0 },
  [NUM.fakeCop]: { kind: "number", owner: L("Unregistered", "미등록"), note: L("Internet phone, registered yesterday", "인터넷전화 · 어제 개통"), reports: 6, said: L("\"Detective, financial crimes\"", "\"지능범죄수사팀 형사\"") },
  [NUM.taemin]: { kind: "number", owner: L("KANG TAEMIN", "강태민"), note: L("Mobile phone", "휴대전화"), reports: 0 },
  [NUM.seo]: { kind: "number", owner: L("SEO HYEJIN", "서혜진"), note: L("Mobile phone, since last month", "휴대전화 · 지난달 개통"), reports: 0 },
  "302-118-445920": { kind: "account", owner: L("CHOI MINSEOK · Hanbit Bank", "최민석 · 한빛은행"), note: L("Personal account, opened 2 weeks ago", "개인 계좌 · 2주 전 개설"), reports: 2 },
  "910-402-118833": { kind: "account", owner: L("KIM JUNHO · Seoul Savings", "김준호 · 서울저축은행"), note: L("Personal account, opened yesterday", "개인 계좌 · 어제 개설"), reports: 5 },
});

/**
 * The calls, voiced. lines: what the caller says (spoken: how the voice reads it). prompt and options: the
 * choice at the end (kind "go" or "no" colours the button the same way in every call). deadline: seconds
 * to choose. endings: what the caller says after each option.
 */
export const CALLS = () => ({
  loan_scam: {
    id: "loan_scam", number: NUM.loanScam, name: L("Unknown", "알 수 없음"), art: "unknown", voice: V.adviser(),
    lines: [
      { text: L("Hello, is this Mr. Han Doyun? This is Park Jiho, a loan adviser at Nuri Bank.", "여보세요, 한도윤 고객님이시죠? 누리은행 대출상담사 박지호입니다.") },
      { text: L("I'm calling about your late father's private loan. Thirty-eight million won, at forty percent a year.", "돌아가신 아버님 사채 건으로 연락드렸어요. 3,800만 원, 연 40퍼센트 이자죠.") },
      { text: L("There's a government refinancing program at 4.9 percent, and you qualify. But your credit record needs a quick fix first.", "연 4.9퍼센트 정부 대환대출이 있는데 고객님이 대상이세요. 다만 신용 기록부터 정리하셔야 해요.") },
      { text: L("If you repay one million five hundred thousand of the old loan today, through our settlement account, the new loan pays out on Monday.", "오늘 기존 대출 중 150만 원을 저희 정산 계좌로 상환하시면, 월요일에 새 대출이 나갑니다.") },
      { text: L("The settlement account is under our manager's name: Choi Minseok, Hanbit Bank, 302-118-445920.", "정산 계좌는 저희 팀장님 명의예요. 한빛은행 302-118-445920, 최민석."),
        spoken: L("The settlement account is under our manager's name: Choi Minseok, Hanbit Bank, three zero two, one one eight, four four five nine two zero.", "정산 계좌는 저희 팀장님 명의예요. 한빛은행 삼공이, 일일팔, 사사오구이공, 최민석."), facts: ["302-118-445920"] },
    ],
    prompt: L("Send ₩1,500,000 to Choi Minseok?", "최민석에게 150만 원을 보낼까요?"),
    options: [
      { id: "send", kind: "go", label: L("Send it", "보낸다"), say: L("Okay. I'll send it now.", "네, 지금 보낼게요.") },
      { id: "refuse", kind: "no", label: L("Hang up", "끊는다"), say: L("I'll call the bank myself.", "은행에 직접 전화해 볼게요.") },
    ],
    endings: {
      send: [{ text: L("Thank you, Mr. Han. You'll hear from us on Monday.", "감사합니다, 고객님. 월요일에 연락드릴게요.") }],
      refuse: [{ text: L("Sir, this offer ends today. If you hang up now—", "고객님, 이 조건은 오늘까지만이에요. 지금 끊으시면—") }],
    },
  },
  loan_real: {
    id: "loan_real", number: NUM.bank, name: L("Nuri Bank", "누리은행"), art: "branch", voice: V.adviserReal(),
    lines: [
      { text: L("Hello, is this Mr. Han Doyun? This is Park Jiho, a loan adviser at Nuri Bank's Guro branch.", "여보세요, 한도윤 고객님이시죠? 누리은행 구로지점 대출상담사 박지호입니다.") },
      { text: L("You asked us about refinancing last month. The government's 4.9 percent program opened today, and your application qualifies.", "지난달 대환대출 문의 주셨죠. 오늘 연 4.9퍼센트 정부 대환대출이 열렸는데, 신청하신 건이 대상이에요.") },
      { text: L("Your father's private loan can be moved into it. You'd pay far less each month.", "아버님 사채를 이 대출로 옮기실 수 있어요. 매달 내시는 돈이 훨씬 줄어요.") },
      { text: L("There's nothing to pay today. Just bring your ID and your salary statement to the branch.", "오늘 내실 돈은 없어요. 신분증이랑 급여명세서만 가지고 지점에 오시면 돼요.") },
      { text: L("I can book you in for Monday at ten, if you like.", "원하시면 월요일 오전 10시로 예약해 드릴게요.") },
    ],
    prompt: L("Book Monday at ten?", "월요일 10시로 예약할까요?"),
    options: [
      { id: "book", kind: "go", label: L("Book it", "예약한다"), say: L("Yes, please book it.", "네, 예약해 주세요.") },
      { id: "refuse", kind: "no", label: L("Hang up", "끊는다"), say: L("I don't do loans over the phone.", "전화로는 대출 얘기 안 합니다.") },
    ],
    endings: {
      book: [{ text: L("Done. Monday at ten, Guro branch. See you then.", "예약됐습니다. 월요일 10시, 구로지점에서 뵐게요.") }],
      refuse: [{ text: L("Of course. You can always call us on 1599-0000.", "알겠습니다. 언제든 1599-0000으로 연락 주세요.") }],
    },
  },
  ryu: {
    id: "ryu", number: NUM.ryu, name: L("Unknown", "알 수 없음"), art: "dad", voice: V.ryu(), deadline: 150,
    deadlineLabel: L("He leaves at five", "5시에 퇴근"),
    lines: [
      { text: L("Mr. Han Doyun? Detective Ryu, Guro Police Station, financial crimes team.", "한도윤 씨죠? 구로경찰서 지능범죄수사팀 류 형사입니다.") },
      { text: L("At 15:12 your Nuri Bank account received three million won from a Ms. Lee Oksoon. She's seventy-one. She was scammed this morning.", "오늘 15시 12분에 한도윤 씨 누리은행 계좌로 이옥순 씨가 300만 원을 보냈습니다. 일흔한 살 어르신이고, 오늘 오전에 사기를 당하셨어요.") },
      { text: L("Your account has been frozen as a fraud account. That happens automatically.", "한도윤 씨 계좌는 사기이용계좌로 지급정지됐습니다. 자동으로 그렇게 돼요.") },
      { text: L("I'm not asking you for anything over the phone. Come to the station tomorrow at ten with your ID, and tell us how your account was used.", "전화로는 아무것도 요구하지 않습니다. 내일 오전 10시에 신분증 가지고 경찰서로 오셔서, 계좌가 어떻게 쓰였는지 말씀해 주세요.") },
      { text: L("If you want to check I'm real, call the station's main number and ask for me. I leave at five.", "제가 진짜인지 확인하시려면 경찰서 대표번호로 전화해서 저를 찾으세요. 저는 5시에 퇴근합니다.") },
    ],
    prompt: L("What do you tell Detective Ryu?", "류 형사에게 뭐라고 할까요?"),
    options: [
      { id: "come", kind: "go", label: L("I'll come at ten", "10시에 가겠다"), say: L("I'll be there at ten. I didn't know.", "10시에 가겠습니다. 저는 몰랐어요.") },
      { id: "taemin", kind: "", label: L("Call Taemin first", "태민에게 먼저 전화한다"), again: true,
        aside: [L("You put the detective on hold and call Taemin.", "형사를 기다리게 하고 태민에게 전화한다."), L("Taemin's phone is switched off.", "태민의 휴대폰이 꺼져 있다.")] },
      { id: "hangup", kind: "no", label: L("Hang up: it's a scam", "끊는다: 사기다"), say: L("Nice try.", "어디서 수작이세요.") },
    ],
    endings: {
      come: [{ text: L("Thank you. Bring every message about that money.", "감사합니다. 그 돈과 관련된 메시지는 전부 가져오세요.") }],
      hangup: [],
    },
    timeout: [{ text: L("It's five. I'll send you a summons by mail, then.", "5시네요. 그럼 출석요구서를 우편으로 보내겠습니다.") }],
  },
  fakecop: {
    id: "fakecop", number: NUM.fakeCop, name: L("Unknown", "알 수 없음"), art: "unknown", voice: V.fakeCop(), deadline: 150,
    deadlineLabel: L("He wants it before five", "5시 전까지"),
    lines: [
      { text: L("Mr. Han Doyun? Detective Ryu, Guro Police Station, financial crimes team.", "한도윤 씨죠? 구로경찰서 지능범죄수사팀 류 형사입니다.") },
      { text: L("Your Nuri Bank account was used by a fraud ring. A victim lost three million won into it today.", "한도윤 씨 누리은행 계좌가 사기 조직에 이용됐습니다. 오늘 피해자가 그 계좌로 300만 원을 잃었어요.") },
      { text: L("You'll be charged as an accomplice unless you cooperate.", "협조하지 않으시면 공범으로 입건됩니다.") },
      { text: L("To prove you're innocent, move your savings to a safe account monitored by the Financial Supervisory Service: Seoul Savings, 910-402-118833.", "무죄를 입증하시려면 금융감독원이 관리하는 안전계좌로 예금을 옮기세요. 서울저축은행 910-402-118833입니다."),
        spoken: L("To prove you're innocent, move your savings to a safe account monitored by the Financial Supervisory Service: Seoul Savings, nine one zero, four zero two, one one eight eight three three.", "무죄를 입증하시려면 금융감독원이 관리하는 안전계좌로 예금을 옮기세요. 서울저축은행 구일공, 사공이, 일일팔팔삼삼입니다."), facts: ["910-402-118833"] },
      { text: L("And don't tell anyone, not even your family. It's a confidential investigation. I need it done before five.", "그리고 가족에게도 말하지 마세요. 비공개 수사입니다. 5시 전에 끝내셔야 해요.") },
    ],
    prompt: L("Move your savings to the safe account?", "안전계좌로 예금을 옮길까요?"),
    options: [
      { id: "move", kind: "go", label: L("Move it", "옮긴다"), say: L("Okay... I'll move it.", "네… 옮길게요.") },
      { id: "hangup", kind: "no", label: L("Hang up", "끊는다"), say: L("I'm calling the station myself.", "경찰서에 직접 전화하겠습니다.") },
    ],
    endings: {
      move: [{ text: L("Good. Stay on the line until it's done.", "좋습니다. 끝날 때까지 전화 끊지 마세요.") }],
      hangup: [],
    },
    timeout: [{ text: L("Hello? You have until five. I'll call again.", "여보세요? 5시까지입니다. 다시 전화하죠.") }],
  },
  mom_alarm: {
    id: "mom_alarm", number: NUM.mom, name: L("Mom", "엄마"), art: "mom", voice: V.mom(),
    lines: [
      { text: L("Doyun-ah... a prosecutor called. He says your account is part of a crime.", "도윤아… 검사라는 사람이 전화했어. 네 계좌가 범죄에 쓰였대.") },
      { text: L("If I move my savings to a safe account, they won't arrest you. I'm at the bank now.", "엄마 예금을 안전계좌로 옮기면 너를 안 잡아간대. 엄마 지금 은행이야.") },
      { text: L("He says I mustn't stay on the phone with anyone. Don't be angry, okay?", "다른 사람이랑은 통화하면 안 된대. 화내지 마, 응?") },
    ],
  },
});

/**
 * The recovery stage: who can be called and what happens. effect: stop (the money stops leaving),
 * tell (Doyun is not alone with it), busy or none (nothing changes).
 */
export const RECOVERY = () => ({
  money: {
    id: "money", mode: "drain", seconds: 150, chunk: 300000, every: 20,
    title: L("19:00 · On the bus", "19:00 · 버스 안"),
    intro: L("The money is leaving the account you sent it to, a bit at a time. Stop it, and don't carry this alone.", "보낸 돈이 그 계좌에서 조금씩 빠져나가고 있다. 멈춰라. 그리고 혼자 짊어지지 마라."),
    risk: L("Leaving their account", "그 계좌에서 빠져나가는 중"),
    contacts: [
      { key: "bank", effect: "stop", voice: V.bank(), lines: [
        L("Nuri Bank fraud desk. I'm requesting a payment stop on the account you sent to, now.", "누리은행 사고신고센터입니다. 송금하신 계좌에 지금 바로 지급정지 요청하겠습니다."),
        L("Report it to the police too, and bring us the certificate within three business days.", "경찰에도 신고하시고, 사건사고사실확인원을 3영업일 안에 가져와 주세요.")] },
      { key: "police", name: L("Police 112", "경찰 112"), number: NUM.police, art: "unknown", effect: "stop", voice: V.police(), lines: [
        L("Police. We've logged your report and asked the bank to freeze that account.", "경찰입니다. 신고 접수했고, 은행에 그 계좌 지급정지를 요청했습니다."),
        L("Come to the station for the certificate.", "확인원은 경찰서에 오셔서 받으세요.")] },
      { key: "fss", name: L("FSS 1332", "금융감독원 1332"), number: NUM.fss, art: "unknown", effect: "stop", voice: V.fss(), lines: [
        L("Financial Supervisory Service. I've requested a payment stop on that account.", "금융감독원입니다. 그 계좌에 지급정지를 요청했습니다.")] },
      { key: "arin", effect: "tell", voice: V.arin(), lines: [
        L("Doyun? How much? Okay. Breathe. I'm coming over.", "도윤아? 얼마나? 알았어. 숨 쉬어. 내가 갈게.")] },
      { key: "mom", effect: "tell", voice: V.mom(), lines: [
        L("Oh, Doyun... It's only money. Come home.", "아이고, 도윤아… 돈은 또 벌면 돼. 집에 와.")] },
      { key: "taemin", effect: "none", voice: V.network(), lines: [
        L("The phone you are calling is switched off.", "전화기가 꺼져 있어 연결할 수 없습니다.")] },
    ],
  },
  mom: {
    id: "mom", mode: "deadline", seconds: 120, atRisk: 4200000,
    title: L("19:00 · On the bus", "19:00 · 버스 안"),
    intro: L("Mom is at the bank with her heart-surgery savings. Stop the transfer before she makes it.", "엄마가 심장 수술비로 모아 둔 돈을 들고 은행에 있다. 이체하기 전에 막아라."),
    risk: L("Mom's savings", "엄마의 예금"),
    contacts: [
      { key: "mom", effect: "busy", voice: V.network(), lines: [
        L("The number you are calling is busy.", "통화 중이어서 연결할 수 없습니다.")] },
      { key: "siwoo", effect: "tell", voice: V.siwoo(), lines: [
        L("Hyung? Mom? The bank is right by school. I'm running there now!", "형? 엄마가? 은행 학교 바로 앞이야. 지금 뛰어갈게!")] },
      { key: "bank", effect: "stop", voice: V.bank(), lines: [
        L("Nuri Bank. I've flagged your mother's account. The branch will hold any transfer to a new account.", "누리은행입니다. 어머님 계좌에 표시해 뒀습니다. 지점에서 새 계좌로 가는 이체를 막을 거예요.")] },
      { key: "police", name: L("Police 112", "경찰 112"), number: NUM.police, art: "unknown", effect: "stop", voice: V.police(), lines: [
        L("Police. Officers are on their way to the branch. Keep trying her phone.", "경찰입니다. 경찰관이 지점으로 출동했습니다. 어머님께 계속 전화해 보세요.")] },
      { key: "arin", effect: "tell", voice: V.arin(), lines: [
        L("Your mom? Call the bank, now! I'm coming.", "어머님이? 지금 당장 은행에 전화해! 나도 갈게.")] },
    ],
  },
});

/** The chapter, as a script over the engine's calls (g). */
export async function chapter(g) {
  const s = g.state;

  // ---------------------------------------------------------------- 06:40 home
  await g.beat(0, "home");
  await g.say(null, L("Friday. Payday.", "금요일. 월급날."));
  await g.say("think", L("Mom's pills: morning, noon, night. Siwoo's lunch money. The rent went out on the first.", "엄마 약은 아침, 점심, 저녁. 시우 점심값. 월세는 1일에 나갔다."));
  g.show("doyun", null);
  await g.say(null, L("A red envelope has been pushed under the door.", "현관문 아래로 빨간 봉투가 밀려 들어와 있다."));
  await g.say("note", L("\"Your father borrowed. You pay. ₩2,000,000 by Sunday. We know where your brother goes to school.\"", "\"아버지가 빌렸으면 아들이 갚는 거다. 일요일까지 200만 원. 동생 학교가 어딘지 우리도 안다.\""));
  await g.say("tv", L("...police say scam calls aimed at people in their twenties have doubled this year...", "...경찰에 따르면 20대를 노린 사기 전화가 올해 두 배로 늘었습니다..."));
  const tv = await g.choose([{ text: L("Turn it off. No time.", "끈다. 시간 없다.") }, { text: L("Keep listening.", "계속 듣는다.") }]);
  if (tv === 1) {
    s.flags.news = true;
    await g.say("tv", L("...no one, not the police, not the prosecutors, not the FSS, will ever ask you to move your money to a \"safe account\" over the phone.", "...경찰도, 검찰도, 금융감독원도 전화로 '안전계좌'에 돈을 옮기라고 하지 않습니다."));
  } else {
    await g.say("think", L("Warnings are for people with time.", "경고는 시간 있는 사람들 얘기다."));
  }
  g.show("doyun", "siwoo");
  await g.say("siwoo", L("Hyung. The school trip money is due Monday. Eighty thousand.", "형. 수학여행비 월요일까지래. 8만 원."));
  const sw = await g.choose([
    { text: L("\"I'll handle it. Don't you worry about money.\"", "\"형이 알아서 할게. 넌 돈 걱정하지 마.\""), chaos: 5 },
    { text: L("\"Money's tight this month. Let's talk tonight, all of us.\"", "\"이번 달은 빠듯해. 오늘 밤에 다 같이 얘기하자.\""), chaos: -5 },
  ]);
  await g.say("siwoo", sw === 0 ? L("...You always say that.", "…형은 맨날 그렇게 말하더라.") : L("Okay. I can skip it, you know.", "응. 나 안 가도 돼, 진짜로."));
  g.show("doyun", "mom");
  await g.say("mom", L("Doyun-ah... did you eat? Take something with you.", "도윤아… 밥은 먹었니? 뭐라도 챙겨 가."));
  await g.say("doyun", L("I'll eat at work, Mom. Take your pills.", "회사에서 먹을게요, 엄마. 약 꼭 드세요."));

  // ---------------------------------------------------------------- 09:10 the plant
  await g.beat(1, "plant");
  g.deposit(2450000, L("Salary · Joint Yolk Department Fruit", "급여 · 조인트 요크 디파트먼트 프루트"), "09:00");
  g.show("doyun", "oh");
  await g.say("oh", L("Han Doyun! Shift lead, starting Monday. Three years on Line 2 without a single bad batch. You earned it.", "한도윤! 월요일부터 조장이다. 2라인에서 3년 동안 불량 한 번 없었잖아. 네가 해낸 거야."));
  await g.say("doyun", L("Thank you, Manager Oh.", "감사합니다, 반장님."));
  g.show("doyun", "taemin");
  await g.say("taemin", L("Shift lead. Congrats, man. Never thought I'd be taking orders from you.", "조장이라. 축하한다. 내가 너한테 지시받을 줄은 몰랐네."));
  await g.say("think", L("We started college together. He finished. I left after a year, when Dad died. Now he's the intern.", "우리는 같이 대학에 들어갔다. 태민이는 졸업했고, 나는 아버지가 돌아가신 해에 그만뒀다. 그런데 지금은 태민이가 인턴이다."));
  await g.text("gu", L("Payday today, right? Sunday. Don't make us visit your mother.", "오늘 월급날이지? 일요일이다. 어머니 찾아가게 만들지 마라."), "09:20");
  await g.text("arin", L("Happy payday!! Saturday, 7pm, the pasta place. I booked it!", "월급날 축하해!! 토요일 저녁 7시, 그 파스타집. 예약했어!"), "09:24");
  await g.say(null, L("At the vending machine, Taemin lowers his voice.", "자판기 앞에서 태민이 목소리를 낮춘다."));
  await g.say("taemin", L("Can I ask you something weird? My bank froze my account. Some mix-up with my ID.", "좀 이상한 부탁 해도 돼? 은행이 내 계좌를 막았어. 신분증 쪽에 뭐가 꼬였대."));
  await g.say("taemin", L("A client's paying me three million tonight for a logo job. Can it go into your account? I'll take it out tomorrow, in cash. Dinner's on me.", "오늘 밤에 로고 작업비 300만 원이 들어오거든. 네 계좌로 받아도 될까? 내일 현금으로 찾아갈게. 밥은 내가 살게."));
  const lend = { text: L("Lend him your account.", "계좌를 빌려준다.") };
  const no = { text: L("\"Sorry. I can't do that.\"", "\"미안. 그건 안 돼.\"") };
  let favor = await g.choose([lend, no, { text: L("\"Who's the client?\"", "\"클라이언트가 누군데?\"") }]);
  if (favor === 2) {
    await g.say("taemin", L("Some online shop. They found me on a freelancer site. It's legit, I swear.", "어떤 온라인 쇼핑몰. 프리랜서 사이트에서 날 찾았대. 멀쩡한 데야, 진짜로."));
    favor = await g.choose([lend, no]);
  }
  if (favor === 0) {
    s.flags.lent = true;
    g.chaos(20, "lent the account");
    await g.say("taemin", L("You're a lifesaver. Seriously. I won't forget this.", "살았다. 진짜로. 이 은혜 안 잊을게."));
  } else {
    await g.say("taemin", L("...Right. Shift lead. Sure.", "…그래. 조장님이시지. 알았어."));
  }

  // ---------------------------------------------------------------- 12:30 the break room: call 1
  await g.beat(2, "breakroom");
  g.show("doyun", null);
  await g.say(null, L("Lunch break. Fourteen minutes left.", "점심시간. 14분 남았다."));
  await g.text("mom", L("Doyun, Taemin's mother called yesterday and asked about your father's debt. I told her how much it was. She was so kind about it. Is that all right?", "도윤아, 어제 태민이 엄마가 전화해서 아버지 빚 얘기를 묻더라. 얼마인지 말해 줬어. 참 다정하게 들어 주더라. 괜찮은 거지?"), "12:31");
  if (s.flags.loanReal)
    g.inbox(L("13 Nov · We received your refinancing inquiry. An adviser at the Guro branch will call you.", "11월 13일 · 대환대출 문의가 접수되었습니다. 구로지점 상담사가 연락드리겠습니다."));
  g.hint(L("A call is coming. While the caller waits, you can check the phone: chats, contacts, the bank, CheckFirst.", "전화가 온다. 상대가 기다리는 동안 휴대폰을 확인할 수 있다. 채팅, 연락처, 은행, 체크퍼스트."));
  const r1 = await g.call(s.flags.loanReal ? "loan_real" : "loan_scam");
  if (s.flags.loanReal) {
    if (r1 === "book") { s.flags.booked = true; g.chaos(-10, "booked the bank"); }
    else { g.chaos(10, "hung up on the real bank"); s.flags.missedBank = true; }
  } else if (r1 === "send") {
    s.flags.paidLoan = true;
    g.pay(1500000, L("CHOI MINSEOK · Hanbit Bank", "최민석 · 한빛은행"));
    s.scammed += 1500000;
    g.chaos(30, "sent the money");
  } else {
    g.chaos(-10, "refused the scam");
  }
  if (!s.flags.loanReal)
    await g.say("think", L("Thirty-eight million. Exactly. How did a stranger know that?", "3,800만 원. 정확히. 모르는 사람이 그걸 어떻게 알았지?"));
  else if (r1 === "book")
    await g.say("think", L("Monday at ten. Maybe this is the way out.", "월요일 10시. 어쩌면 이게 빠져나갈 길일지도."));
  else
    await g.say("think", L("A bank calling about Dad's debt. Everyone is a scammer these days.", "아버지 빚 얘기를 하는 은행 전화라니. 요즘은 다 사기꾼이다."));

  // ---------------------------------------------------------------- 16:50 call 2, against the clock
  await g.beat(3, "plant_late");
  if (s.flags.lent) {
    g.deposit(3000000, L("LEE OKSOON", "이옥순"), "15:12");
    await g.text("taemin", L("Did it come in?? I'll pick it up tomorrow morning. I owe you big!!", "들어왔어?? 내일 아침에 찾으러 갈게. 진짜 신세 진다!!"), "15:20");
    g.freeze(L("16:41 · This account is frozen: it received money reported as fraud. Call 1599-0000.", "16:41 · 사기 피해금이 입금되어 이 계좌가 지급정지되었습니다. 1599-0000으로 문의하세요."));
    await g.say("think", L("Frozen? My salary is in there.", "지급정지? 월급이 거기 있는데."));
    const r2 = await g.call("ryu");
    if (r2 === "come") { s.flags.cooperated = true; g.chaos(-10, "agreed to go to the police"); }
    else { s.flags.dodged = true; g.chaos(10, r2 === "timeout" ? "let the detective go" : "hung up on the police"); }
    await g.say("think", L("Seventy-one. Her money is sitting in my account.", "일흔한 살. 그분 돈이 내 계좌에 있다."));
  } else {
    const r2 = await g.call("fakecop");
    if (r2 === "move") {
      s.flags.movedSavings = true;
      const all = s.balance;
      g.pay(all, L("KIM JUNHO · Seoul Savings", "김준호 · 서울저축은행"));
      s.scammed += all;
      g.chaos(30, "moved the savings");
    } else {
      g.chaos(-10, "hung up on the fake police");
      await g.say("think", s.flags.news
        ? L("\"No one will ever ask you to move your money.\" The news said it this morning.", "\"전화로 돈을 옮기라고 하지 않습니다.\" 아침 뉴스에서 그랬다.")
        : L("A detective who wants my savings moved. Since when do the police need my money?", "내 예금을 옮기라는 형사라니. 경찰이 언제부터 내 돈이 필요했지?"));
    }
  }

  // ---------------------------------------------------------------- 19:00 the bus: recovery
  await g.beat(4, "bus");
  if (s.scammed > 0) {
    await g.say("think", L("The money. It's gone. No... it's going.", "돈이… 없다. 아니, 빠져나가고 있다."));
    const r = await g.recovery("money", s.scammed);
    s.flags.saved = r.saved;
    if (!r.told) g.chaos(10, "told no one");
  } else {
    await g.call("mom_alarm");
    const r = await g.recovery("mom");
    s.flags.momLost = r.lost > 0;
    if (r.lost > 0) g.chaos(20, "Mom's savings gone");
    if (!r.told) g.chaos(10, "told no one");
  }

  // ---------------------------------------------------------------- 23:40 night
  await g.beat(5, "night");
  const usable = s.frozen ? 0 : s.balance;
  await g.say(null, s.frozen
    ? L(`The account is frozen. ₩2,000,000 is due on Sunday, and there is nothing to pay it with.`, `계좌는 막혔다. 일요일까지 200만 원인데, 낼 돈이 없다.`)
    : usable >= 2000000
      ? L(`₩${usable.toLocaleString("en-US")} left. Enough for Mr. Gu. Nothing for anything else.`, `남은 돈 ${usable.toLocaleString("ko-KR")}원. 구 실장 몫은 된다. 다른 건 아무것도 안 된다.`)
      : L(`₩${usable.toLocaleString("en-US")} left. Short of the ₩2,000,000 due on Sunday.`, `남은 돈 ${usable.toLocaleString("ko-KR")}원. 일요일까지 200만 원이 모자란다.`));
  if (s.flags.momLost) await g.say(null, L("In the kitchen, Mom is crying quietly, so Siwoo won't hear.", "부엌에서 엄마가 시우가 깨지 않게 소리 죽여 울고 있다."));
  if (s.flags.booked) await g.say("think", L("Monday at ten, the bank. Hold on until Monday.", "월요일 10시, 은행. 월요일까지만 버티자."));
  if (s.flags.cooperated) await g.say("think", L("Tomorrow at ten, the station. And Taemin still isn't answering.", "내일 10시, 경찰서. 그리고 태민이는 아직도 전화를 안 받는다."));
  await g.text("arin", L("Still on for tomorrow? I can pay this time, you know.", "내일 그대로지? 이번엔 내가 내도 돼, 알지?"), "23:41");
  const a = await g.choose([
    { text: L("Tell her the truth about today.", "오늘 있었던 일을 사실대로 말한다."), chaos: -10 },
    { text: L("\"Of course. My treat.\"", "\"당연하지. 내가 살게.\""), chaos: 10 },
  ]);
  if (a === 0) s.flags.toldArin = true;
  await g.text("seo", L("Mr. Han, I heard you had a hard day. Your father's lenders are difficult people. Call me anytime. I can help.", "한도윤 님, 오늘 힘든 하루였다고 들었어요. 아버님 채권자들이 만만한 사람들이 아니죠. 언제든 연락 주세요. 도와드릴 수 있어요."), "23:44");
  await g.say("think", L("Heard? From whom?", "들었다고? 누구한테?"));
  await g.text("unknown", L("You did well today, Doyun. Tomorrow will be harder.", "오늘 잘 버텼네, 도윤. 내일은 더 힘들 거야."), "23:46");
  g.show(null, null);
  await g.say(null, L("A thud from the kitchen.", "부엌에서 쿵 하는 소리."));
  g.show("doyun", "mom");
  await g.say(null, L("Mom is on the floor, one hand on her chest.", "엄마가 가슴에 손을 얹은 채 바닥에 쓰러져 있다."));
  const together = s.flags.toldArin || s.chaos < 50;
  if (together) {
    g.show("doyun", "arin");
    await g.say("arin", L("I've got her. Hold her hand. I'm calling 119.", "내가 볼게. 손 잡아 드려. 119 부를게."));
    await g.say(null, L("You are not alone in the room. That is the only thing tonight that is not falling apart.", "방 안에 혼자가 아니다. 오늘 밤 무너지지 않은 건 그것 하나뿐이다."));
  } else {
    await g.say(null, L("No one else is awake. Your hands shake on the screen: 1, 1, 9.", "깨어 있는 사람은 아무도 없다. 화면 위에서 손이 떨린다. 1, 1, 9."));
  }
  g.show(null, null);
  await g.say(null, L("On the table, Dad's old watch. The second hand stops.", "식탁 위, 아버지의 낡은 시계. 초침이 멈춘다."));
  await g.say(null, L("Then it starts to turn backward.", "그리고 거꾸로 돌기 시작한다."));
  await g.rewind();
  await g.end();
}
