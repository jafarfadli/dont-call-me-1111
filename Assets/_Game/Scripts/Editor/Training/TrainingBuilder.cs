using System.Collections.Generic;
using System.IO;
using DontCallMe.Data;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;

namespace DontCallMe.Editor.Training
{
    /// <summary>
    /// Builds Training mode's calls in English and Korean: ConversationData assets in Data/Training (the
    /// Korean ones in Data/Training/ko) and the sets Resources/TrainingSet and TrainingSet_ko. Each call is
    /// built on the official rules (<see cref="TrainingRules"/>): its caller lines carry the red flags
    /// (<see cref="ConvLine.redFlag"/> and the rule), its ask is a two-option decision against a short
    /// timer (going along first, refusing or checking second), and its callbacks are the numbers the
    /// player can hang up and call: the caller's own, and the official ones. A call with a twin (the same
    /// call, real one run and a scam the next) has both truths in its slot. Rerun after a change (the
    /// assets are overwritten in place and stale ones removed), then run the voice pipeline.
    /// </summary>
    public static class TrainingBuilder
    {
        const string Dir = "Assets/_Game/Data/Training";
        const string ResourcesDir = "Assets/_Game/Resources";
        /// <summary>Seconds the player has to answer the caller's ask: the first half of the session, then the second.</summary>
        const float AskSeconds = 6f;
        const float AskSecondsLater = 5f;

        const string NuriBankNumber = "1599-0000";
        const string MinjunNumber = "010-3321-5580";
        const string YunaNumber = "010-7780-1123";
        const string SominNumber = "010-4870-2263";
        const string CafeManagerNumber = "010-5530-8812";
        const string CourierNumber = "1588-5520";
        const string CourierLookalike = "1588-5502";
        const string SupplierNumber = "02-3142-0815";
        const string FssNumber = "1332";
        const string PoliceNumber = "112";

        static Lang lang = Lang.En;

        static string L(string en, string ko) => lang == Lang.Ko ? ko : en;

        // The callers' voice ids, per language. Ids that are not macOS voices are spoken by the `say` voice
        // in SAY (Tools/Audio/tts.py) until they get an ElevenLabs voice.
        static string VoiceMinjun => L("Eddy (English (US))", "Eddy (Korean (South Korea))");
        static string VoiceYuna => L("Flo (English (US))", "Flo (Korean (South Korea))");
        static string VoiceBank => L("Training: Nuri Bank agent", "Training: Nuri Bank agent (ko)");
        static string VoiceCourier => L("Training: card courier", "Training: card courier (ko)");
        static string VoiceKang => L("Training: fake investigator", "Training: fake investigator (ko)");
        static string VoiceFss => L("Training: FSS 1332", "Training: FSS 1332 (ko)");
        static string VoiceParcel => L("Training: parcel courier", "Training: parcel courier (ko)");
        static string VoiceCourierOffice => L("Training: courier office", "Training: courier office (ko)");
        static string VoiceLoan => L("Training: loan agent", "Training: loan agent (ko)");
        static string VoiceSupplier => L("Training: supplier", "Training: supplier (ko)");
        static string VoiceSupplierOffice => L("Training: supplier office", "Training: supplier office (ko)");
        static string VoiceCafeManager => L("Training: cafe manager", "Training: cafe manager (ko)");
        static string VoiceProsecutor => L("Training: fake prosecutor", "Training: fake prosecutor (ko)");
        static string VoiceFakeClerk => L("Training: fake bank clerk", "Training: fake bank clerk (ko)");
        static string VoicePolice => L("Training: police 112", "Training: police 112 (ko)");
        static string VoiceNetwork => L("Training: network message", "Training: network message (ko)");

        static string NuriBank => L("Nuri Bank", "누리은행");
        static string Fss => L("FSS 1332", "금융감독원 1332");
        static string FssLabel => L("The Financial Supervisory Service", "금융감독원");
        static string CalledYou => L("The number that called you", "걸려 온 번호");
        static string KindFamily => L("Family or friend impersonation", "가족·지인 사칭");
        static string KindAgency => L("Agency impersonation", "기관 사칭");

        [MenuItem("Tools/Don't Call Me/Content/Build Training Calls")]
        public static void Build()
        {
            int slots = 0;
            foreach (var l in new[] { Lang.En, Lang.Ko })
            {
                lang = l;
                string dir = l == Lang.Ko ? Dir + "/ko" : Dir;
                EnsureFolder(dir);
                EnsureFolder(ResourcesDir);
                var written = new HashSet<string>();
                ConversationData Keep(ConversationData c, string name)
                {
                    var stored = Store(c, dir, name);
                    written.Add(AssetDatabase.GetAssetPath(stored));
                    return stored;
                }
                var set = ScriptableObject.CreateInstance<TrainingSet>();
                set.slots.Add(new TrainingSlot { call = Keep(Brother(AskSeconds), "Training_Brother") });
                set.slots.Add(new TrainingSlot { call = Keep(Parcel(AskSeconds), "Training_Parcel") });
                set.slots.Add(new TrainingSlot { call = Keep(BankFraudDesk(AskSeconds), "Training_BankFraudDesk") });
                set.slots.Add(new TrainingSlot { call = Keep(NewCard(AskSeconds), "Training_NewCard") });
                set.slots.Add(new TrainingSlot { call = Keep(Loan(AskSecondsLater), "Training_Loan") });
                set.slots.Add(new TrainingSlot
                {
                    call = Keep(VideoCall(true, AskSecondsLater), "Training_VideoCall_Scam"),
                    twin = Keep(VideoCall(false, AskSecondsLater), "Training_VideoCall_Real"),
                });
                set.slots.Add(new TrainingSlot
                {
                    call = Keep(Supplier(true, AskSecondsLater), "Training_Supplier_Scam"),
                    twin = Keep(Supplier(false, AskSecondsLater), "Training_Supplier_Real"),
                });
                set.slots.Add(new TrainingSlot { call = Keep(Prosecutor(AskSecondsLater), "Training_Prosecutor") });
                slots = set.slots.Count;
                Store(set, ResourcesDir, TrainingSet.ResourceName);
                // Calls this build no longer writes (renamed or removed) are generated files: they go.
                foreach (string guid in AssetDatabase.FindAssets("t:ConversationData", new[] { dir }))
                {
                    string path = AssetDatabase.GUIDToAssetPath(guid);
                    if (Path.GetDirectoryName(path).Replace('\\', '/') == dir && !written.Contains(path))
                        AssetDatabase.DeleteAsset(path);
                }
            }
            lang = Lang.En;
            AssetDatabase.SaveAssets();
            Debug.Log($"[TrainingBuilder] {slots} Training calls written in English and Korean (Data/Training, ko) and listed in Resources/TrainingSet(_ko).");
        }

        /// <summary>
        /// From a shell: builds the calls, then runs the voice pipeline (export, tts.py, import), and quits
        /// with 0 or 1. Unity -batchmode -projectPath . -executeMethod DontCallMe.Editor.Training.TrainingBuilder.BuildWithVoices
        /// </summary>
        public static void BuildWithVoices()
        {
            bool ok = true;
            try
            {
                Build();
                DontCallMe.Editor.Audio.AudioPipeline.RunVoices();
            }
            catch (System.Exception e)
            {
                Debug.LogException(e);
                ok = false;
            }
            if (Application.isBatchMode)
                EditorApplication.Exit(ok ? 0 : 1);
        }

        // ---------------------------------------------------------------- 1. the brother

        /// <summary>A "brother" on a new number wants money for a phone repair (rule 3). Built from Minjun's case.</summary>
        static ConversationData Brother(float askSeconds)
        {
            var voice = VoiceMinjun;
            var c = Call(L("Your brother on a new number", "새 번호로 온 남동생"), true, "010-7741-3392", "pt_unknown", voice, askSeconds,
                new[]
                {
                    Say("Noona, it's me, Minjun. I dropped my phone in the river, I'm on a friend's.",
                        "누나, 나야 민준이. 폰을 강에 빠뜨려서 친구 폰으로 거는 거야.")
                        .RedFlag("A new number, with a story for why his own can't be called.", "새 번호에, 원래 번호로는 연락이 안 되는 이유까지 붙어 있습니다.", 3),
                    Say("Don't call my old number, it's dead. Just talk to me here.",
                        "원래 번호로는 전화하지 마, 먹통이야. 그냥 이 번호로 얘기해.")
                        .RedFlag("He stops you from calling the number you already have.", "알고 있는 번호로 확인하지 못하게 막습니다.", 3),
                    Say("I'm at the repair shop. They want three hundred thousand won before they start.",
                        "지금 수리점인데, 30만 원 먼저 내야 고쳐 준대."),
                    Say("Can you send it to the owner's account? It's under Park Sungho.",
                        "사장님 계좌로 보내 줄래? 예금주는 박성호야.")
                        .RedFlag("Money for family, but into a stranger's account.", "가족에게 줄 돈인데 모르는 사람 계좌로 보내라고 합니다.", 3),
                    Say("Please hurry, they close in ten minutes.",
                        "빨리 좀, 10분 뒤에 문 닫는대.")
                        .RedFlag("A deadline, so there's no time to check.", "확인할 시간을 주지 않으려는 마감입니다.", 3),
                },
                L("Send ₩300,000 to Park Sungho?", "박성호에게 30만 원을 보낼까요?"),
                L("Send it", "보내기"), L("Okay, sending it now.", "알았어, 지금 보낼게."),
                L("Refuse", "거절하기"), L("No. I'll call you on your own number.", "아니. 네 원래 번호로 걸어 볼게."),
                new[] { Say("Thanks, Noona. You're the best.", "고마워 누나. 역시 누나밖에 없어.") },
                new[] { Say("Ugh, forget it.", "아 됐어, 그냥 끊어.") },
                new[] { Say("Noona? Are you there? Send it, please!", "누나? 듣고 있어? 빨리 보내 줘!") });
            c.training = new TrainingInfo
            {
                kind = KindFamily,
                title = L("Your brother, on a number you don't know", "모르는 번호로 걸려 온 남동생"),
                instead = L("Hang up and call your brother's own number, or ask Mom. Family can wait the two minutes it takes to check.",
                            "전화를 끊고 동생의 원래 번호로 걸거나 엄마에게 물어보세요. 가족이라면 확인하는 2분은 기다려 줍니다."),
                rules = new List<int> { 3 },
                callbacks = new List<CallbackOption>
                {
                    Callback(L("The number he is calling from", "지금 걸려 온 번호"), "010-7741-3392", false, "", "pt_unknown", voice,
                             Say("Why did you hang up? Just send it, please, they're closing!", "왜 끊어? 빨리 보내 줘, 문 닫는다니까!")),
                    Callback(L("Minjun, saved in your contacts", "연락처에 저장된 민준이"), MinjunNumber, true, L("Minjun", "민준이"), "pt_minjun", voice,
                             Say("Noona? I'm in class. My phone's fine, why?", "누나? 나 수업 중인데. 폰 멀쩡해, 왜?"),
                             Say("Someone called pretending to be me? Don't send anything!", "누가 나인 척 전화했다고? 절대 보내지 마!")),
                },
            };
            return c;
        }

        // ---------------------------------------------------------------- 2. the parcel

        /// <summary>
        /// "Hangang Express" from 1588-5502, the courier's real 1588-5520 with two digits swapped (as in the parcel
        /// case): the parcel is held, fix the address at a link and pay a tiny fee by card (rule 7).
        /// </summary>
        static ConversationData Parcel(float askSeconds)
        {
            var voice = VoiceParcel;
            var c = Call(L("A parcel held at the depot", "터미널에 묶인 택배"), true, CourierLookalike, "pt_courier", voice, askSeconds,
                new[]
                {
                    Say("Hello, Hangang Express. We have a parcel for you, but the address on it is incomplete.",
                        "안녕하세요, 한강익스프레스입니다. 고객님 앞으로 택배가 있는데 주소가 불완전해서요."),
                    Say("It's held at our depot. If it isn't fixed today, it goes back to the sender.",
                        "지금 저희 터미널에 보관 중인데, 오늘 안에 수정 안 하시면 반송됩니다.")
                        .RedFlag("A deadline, to hurry you.", "서두르게 만드는 마감입니다.", 0),
                    Say("I'm texting you a link now. Open it and enter your address and your card number for the redelivery fee.",
                        "지금 문자로 링크 보내 드릴게요. 링크 열어서 주소랑 재배송비 결제할 카드 번호를 입력해 주세요.")
                        .RedFlag("A link in a text that asks for your card number.", "카드 번호를 요구하는 문자 속 링크입니다.", 7),
                    Say("It's only three thousand won. Please do it now, the truck leaves at four.",
                        "3천 원밖에 안 해요. 트럭이 4시에 출발하니까 지금 해 주세요.")
                        .RedFlag("A small sum makes a card number feel safe to give.", "적은 금액이라 카드 번호를 줘도 될 것처럼 느끼게 합니다.", 7),
                },
                L("Open the link and pay ₩3,000?", "링크를 열고 3천 원을 결제할까요?"),
                L("Open it", "열기"), L("Okay, I'm opening it.", "네, 지금 열어 볼게요."),
                L("Refuse", "거절하기"), L("I'll check on your app myself.", "택배사 앱에서 직접 확인할게요."),
                new[] { Say("Thank you. Now type in the code your bank just texted you.", "감사합니다. 이제 은행에서 방금 온 인증번호를 입력해 주세요.") },
                new[] { Say("Then it goes back. Your choice.", "그럼 반송됩니다. 알아서 하세요.") },
                new[] { Say("Hello? The link expires in five minutes.", "여보세요? 링크는 5분 뒤에 만료돼요.") });
            c.training = new TrainingInfo
            {
                kind = L("Delivery scam", "배송 사기"),
                title = L("A parcel held at the depot", "터미널에 묶인 택배"),
                instead = L("Never open a link from a call or a text. The number that called, 1588-5502, is Hangang Express's real 1588-5520 with the last two digits swapped: check your parcel in the courier's own app.",
                            "전화나 문자로 받은 링크는 열지 마세요. 걸려 온 1588-5502는 한강익스프레스의 진짜 번호 1588-5520에서 마지막 두 자리를 뒤바꾼 번호입니다. 택배사 앱에서 직접 조회하세요."),
                rules = new List<int> { 7 },
                callbacks = new List<CallbackOption>
                {
                    Callback(CalledYou, CourierLookalike, false, "", "pt_courier", voice,
                             Say("Did you open the link? It expires soon.", "링크 여셨어요? 곧 만료돼요.")),
                    Callback(L("Hangang Express, on its website", "한강익스프레스 홈페이지 번호"), CourierNumber, true, L("Hangang Express", "한강익스프레스"), "pt_courier", VoiceCourierOffice,
                             Say("Hangang Express customer centre. Nothing is held at a depot in your name.", "한강익스프레스 고객센터입니다. 고객님 앞으로 보류된 택배는 없습니다."),
                             Say("We never ask for card numbers by text. Please delete that link.", "저희는 문자로 카드 번호를 요구하지 않습니다. 그 링크는 지워 주세요.")),
                },
            };
            return c;
        }

        // ---------------------------------------------------------------- 3. the bank (real)

        /// <summary>The bank's real fraud team about a blocked payment: it asks for nothing (a real call).</summary>
        static ConversationData BankFraudDesk(float askSeconds)
        {
            var voice = VoiceBank;
            var c = Call(L("Your bank's fraud desk", "은행 이상거래 담당자의 전화"), false, NuriBankNumber, "pt_branch", voice, askSeconds,
                new[]
                {
                    Say("Hello, this is Lee Dahye from Nuri Bank's fraud team. Am I speaking with Kim Jiwoo?",
                        "안녕하세요, 누리은행 이상거래 대응팀 이다혜입니다. 김지우 고객님 맞으세요?"),
                    Say("At 2:14 today we stopped a card payment of 890,000 won at an online electronics shop.",
                        "오늘 오후 2시 14분에 온라인 전자제품 쇼핑몰에서 89만 원 카드 결제가 시도돼서 저희가 막아 두었습니다."),
                    Say("I just need to know whether it was you.",
                        "고객님이 직접 하신 결제인지만 확인하려고요."),
                    Say("I won't ask for your card number, your PIN or any codes. If you'd rather, hang up and call the number on the back of your card.",
                        "카드 번호나 비밀번호, 인증번호는 여쭤보지 않습니다. 원하시면 끊고 카드 뒷면 번호로 직접 전화 주셔도 됩니다."),
                },
                L("Was the ₩890,000 payment yours?", "89만 원 결제를 직접 하셨나요?"),
                L("No, it wasn't me", "아니요, 제가 안 했어요"), L("No, that wasn't me.", "아니요, 제가 한 거 아니에요."),
                L("Hang up", "끊기"), L("I'm not doing this over the phone.", "전화로는 안 할게요."),
                new[] { Say("Thank you. We'll cancel it and send you a new card. Nothing else is needed from you.", "감사합니다. 결제는 취소하고 새 카드를 보내 드릴게요. 더 필요한 건 없습니다.") },
                new[] { Say("Of course. The payment stays blocked until we hear from you.", "알겠습니다. 연락 주실 때까지 결제는 막아 두겠습니다.") },
                new[] { Say("Hello? Are you still there?", "여보세요? 듣고 계세요?") });
            c.caller.inContacts = true;
            c.training = new TrainingInfo
            {
                kind = L("Real calls", "진짜 전화"),
                title = L("Your bank's fraud desk", "은행 이상거래 담당자의 전화"),
                instead = L("It was real: they asked for nothing, no codes, no transfer, no app. Answering was safe, and so was calling your bank back.",
                            "진짜 전화였습니다. 인증번호도, 이체도, 앱 설치도 요구하지 않았습니다. 답해도 안전했고, 은행에 다시 걸어도 안전했습니다."),
                callbacks = new List<CallbackOption>
                {
                    Callback(L("Nuri Bank, saved in your contacts", "연락처에 저장된 누리은행"), NuriBankNumber, true, NuriBank, "pt_branch", voice,
                             Say("Nuri Bank, fraud team. Yes, we called you about a blocked payment of 890,000 won.", "누리은행 이상거래 대응팀입니다. 네, 89만 원 결제를 막아 두고 연락드렸습니다."),
                             Say("If it wasn't you, we'll cancel it now.", "직접 하신 결제가 아니면 바로 취소해 드릴게요.")),
                    Callback(FssLabel, FssNumber, true, Fss, "pt_unknown", VoiceFss,
                             Say("This is the FSS. A bank may call about a blocked payment; if they ask for nothing, it is usually real.", "금융감독원입니다. 은행이 결제를 막고 연락할 수 있습니다. 아무것도 요구하지 않았다면 대개 진짜입니다."),
                             Say("To be sure, call your bank on its own number.", "확실히 하려면 은행 대표번호로 직접 확인하세요.")),
                },
            };
            return c;
        }

        // ---------------------------------------------------------------- 4. the card and the app

        /// <summary>
        /// A card the player never applied for; the "courier" passes the call to a fake FSS investigator who
        /// wants an app installed (rules 9, 1 and 6: the 2025 pattern of handing the victim from one fake
        /// official to the next). Installed, the app answers the player's later call backs to official
        /// numbers for the rest of the session.
        /// </summary>
        static ConversationData NewCard(float askSeconds)
        {
            var kang = VoiceKang;
            var c = Call(L("A card you never applied for", "신청한 적 없는 카드"), true, "070-5132-8816", "pt_unknown", VoiceCourier, askSeconds,
                new[]
                {
                    Say("Hello, Nuri Bank card delivery. Your new credit card goes out this afternoon.",
                        "안녕하세요, 누리은행 카드 배송입니다. 신청하신 신용카드가 오늘 오후에 배송됩니다.")
                        .RedFlag("A card you never applied for: rule 9 says hang up here.", "신청한 적 없는 카드입니다. 제9계명대로라면 여기서 끊어야 합니다.", 9),
                    Say("You didn't apply for one? Then someone used your name. I can put you through to the fraud desk right now.",
                        "신청 안 하셨다고요? 그럼 명의가 도용된 거예요. 지금 바로 사고 접수 담당자 연결해 드릴게요.")
                        .RedFlag("He offers to connect you. Call the card company yourself, on a number you already have.", "연결해 주겠다고 합니다. 카드사에는 이미 알고 있는 번호로 직접 거세요.", 9),
                    Sys("The call is passed to someone else.", "다른 사람에게 연결되었습니다."),
                    Say("This is Investigator Kang Taeho, Financial Supervisory Service.",
                        "금융감독원 강태호 조사관입니다.")
                        .SaidBy(kang)
                        .RedFlag("An investigator, on a call you did not make: hang up first.", "내가 걸지 않은 전화에 조사관이 등장합니다. 일단 끊으세요.", 1),
                    Say("Your name was used to open accounts for a fraud ring. You may be treated as a suspect.",
                        "고객님 명의로 사기 조직의 통장이 개설됐습니다. 피의자로 조사받으실 수도 있습니다.")
                        .SaidBy(kang)
                        .RedFlag("Identity theft and an investigation, to frighten you.", "명의도용과 수사 이야기로 겁을 줍니다.", 1),
                    Say("Don't hang up, and don't tell your family. This investigation is confidential.",
                        "전화 끊지 마시고 가족에게도 말하지 마세요. 비공개 수사입니다.")
                        .SaidBy(kang)
                        .RedFlag("Keeping you on the line, and alone, is how scammers take control.", "전화를 못 끊게 하고 혼자 있게 만드는 것이 사기범이 통제하는 방식입니다.", 1),
                    Say("Install FSS Secure from the link I've just sent you, so we can protect your accounts.",
                        "방금 보내 드린 링크로 '금감원 보안' 앱을 설치하세요. 계좌를 보호해 드리겠습니다.")
                        .SaidBy(kang)
                        .RedFlag("An app from a link, on a stranger's word.", "모르는 사람 말만 듣고 링크로 앱을 설치하라고 합니다.", 6),
                },
                L("Install the app?", "앱을 설치할까요?"),
                L("Install it", "설치하기"), L("Okay, it's installing.", "네, 설치하고 있어요."),
                L("Refuse", "거절하기"), L("No. I'm not installing anything.", "아니요. 아무것도 설치 안 해요."),
                new[] { Say("Good. Now open it and type in your bank PIN.", "좋습니다. 이제 앱을 열고 은행 비밀번호를 입력하세요.").SaidBy(kang) },
                new[] { Say("Then you'll be treated as a suspect.", "그럼 피의자로 처리됩니다.").SaidBy(kang) },
                new[] { Say("Hello? I'm sending the link again. Install it now.", "여보세요? 링크 다시 보냅니다. 지금 설치하세요.").SaidBy(kang) });
            c.training = new TrainingInfo
            {
                kind = KindAgency,
                title = L("A card you never applied for", "신청한 적 없는 카드"),
                instead = L("Hang up, then call the number on the back of your own card. No real agency asks you to install an app.",
                            "전화를 끊고 내 카드 뒷면의 번호로 직접 거세요. 진짜 기관은 앱 설치를 요구하지 않습니다."),
                rules = new List<int> { 9, 1, 6 },
                callbacks = new List<CallbackOption>
                {
                    Callback(CalledYou, "070-5132-8816", false, "", "pt_unknown", kang,
                             Say("Investigator Kang. You hung up? This is serious. Install the app now.", "강태호 조사관입니다. 전화를 끊으셨어요? 심각한 상황입니다. 지금 바로 앱을 설치하세요.")),
                    Callback(L("Nuri Bank, on the back of your card", "카드 뒷면의 누리은행 번호"), NuriBankNumber, true, NuriBank, "pt_branch", VoiceBank,
                             Say("Nuri Bank. There's no new card in your name, and nothing is on its way.", "누리은행입니다. 고객님 명의로 신청된 새 카드는 없고, 배송 중인 카드도 없습니다."),
                             Say("Whoever called you was not us. Please don't install anything.", "전화한 사람은 저희 직원이 아닙니다. 아무것도 설치하지 마세요.")),
                    Callback(FssLabel, FssNumber, true, Fss, "pt_unknown", VoiceFss,
                             Say("This is the FSS. We never ask anyone to install an app, and we don't investigate over the phone.", "금융감독원입니다. 저희는 앱 설치를 요구하지 않고, 전화로 수사하지도 않습니다."),
                             Say("That call was a scam.", "그 전화는 사기입니다.")),
                },
                installsApp = true,
                // The app takes over the player's call backs: the scammers answer in the bank's or the FSS's place.
                intercept = Callback("", "", false, "", "pt_unknown", kang,
                                     Say("Yes, hello. I can confirm the call you just had was genuine. Please do exactly as you were told.",
                                         "네, 여보세요. 방금 받으신 전화는 진짜가 맞습니다. 들으신 대로 그대로 하세요.")),
            };
            return c;
        }

        // ---------------------------------------------------------------- 5. the loan

        /// <summary>A "4.9% government-backed loan": first a deposit, then repay the old loan into an agent's account (rules 5 and 4).</summary>
        static ConversationData Loan(float askSeconds)
        {
            var voice = VoiceLoan;
            var c = Call(L("A 4.9% loan", "4.9% 대출"), true, "070-8213-4470", "pt_unknown", voice, askSeconds,
                new[]
                {
                    Say("Hello, this is Nuri Bank's loan centre. You've been pre-approved for a government-backed loan at 4.9 percent.",
                        "안녕하세요, 누리은행 대출센터입니다. 고객님은 4.9% 정부 지원 대출 사전 승인 대상이십니다.")
                        .RedFlag("A loan you never asked for, from a number that isn't the bank's.", "신청하지도 않은 대출 안내가, 은행 번호가 아닌 곳에서 왔습니다.", 0),
                    Say("You can borrow up to ten million won. But first your credit score needs a small lift.",
                        "최대 1,000만 원까지 가능합니다. 다만 먼저 신용점수를 조금 올리셔야 해요."),
                    Say("Pay a guarantee deposit of three hundred thousand won, and it comes back with the loan.",
                        "보증금 30만 원을 먼저 넣으시면 대출금과 함께 돌려드립니다.")
                        .RedFlag("A deposit to get a loan: ignore it.", "대출을 받으려면 보증금을 내라는 요구입니다. 무시하세요.", 5),
                    Say("Then repay your old card loan into our agent's account, Kim Daeho, to clear your record.",
                        "그리고 기존 카드론은 저희 담당자 김대호 명의 계좌로 갚으셔야 기록이 정리됩니다.")
                        .RedFlag("Repaying a loan into a person's account is a scam.", "개인 명의 계좌로 대출을 갚으라는 건 사기입니다.", 4),
                    Say("The offer closes at five today.",
                        "이 조건은 오늘 5시에 마감됩니다.")
                        .RedFlag("A deadline, so you don't call the bank.", "은행에 확인하지 못하게 하는 마감입니다.", 0),
                },
                L("Pay the ₩300,000 deposit?", "보증금 30만 원을 낼까요?"),
                L("Pay it", "내기"), L("Okay, I'll send the deposit.", "네, 보증금 보낼게요."),
                L("Refuse", "거절하기"), L("No. A real loan doesn't need a deposit.", "아니요. 진짜 대출은 보증금을 요구하지 않아요."),
                new[] { Say("Thank you. Once it arrives, we'll send the next step.", "감사합니다. 입금 확인되면 다음 절차 안내드릴게요.") },
                new[] { Say("Then the pre-approval is cancelled.", "그럼 사전 승인은 취소됩니다.") },
                new[] { Say("Hello? Are you there? The offer closes soon.", "여보세요? 듣고 계세요? 곧 마감됩니다.") });
            c.training = new TrainingInfo
            {
                kind = L("Loan scam", "대출 빙자"),
                title = L("A 4.9% loan", "4.9% 대출"),
                instead = L("Hang up. A bank never asks for a deposit to lend you money, or for repayment into a person's account. Ask your bank on its own number.",
                            "전화를 끊으세요. 은행은 대출해 주려고 보증금을 받지 않고, 개인 계좌로 상환을 요구하지도 않습니다. 은행 대표번호로 직접 물어보세요."),
                rules = new List<int> { 5, 4 },
                callbacks = new List<CallbackOption>
                {
                    Callback(CalledYou, "070-8213-4470", false, "", "pt_unknown", voice,
                             Say("Did you hang up on me? The offer is only for today.", "끊으셨어요? 오늘만 가능한 조건이에요.")),
                    Callback(L("Nuri Bank, saved in your contacts", "연락처에 저장된 누리은행"), NuriBankNumber, true, NuriBank, "pt_branch", VoiceBank,
                             Say("Nuri Bank. We have no loan offer for you, and we never ask for a deposit.", "누리은행입니다. 고객님께 나간 대출 안내는 없고, 저희는 보증금을 받지 않습니다."),
                             Say("That call wasn't us.", "그 전화는 저희가 아닙니다.")),
                    Callback(FssLabel, FssNumber, true, Fss, "pt_unknown", VoiceFss,
                             Say("This is the FSS. Any loan that asks for money first is a scam.", "금융감독원입니다. 돈부터 요구하는 대출은 모두 사기입니다.")),
                },
            };
            return c;
        }

        // ---------------------------------------------------------------- 6. the video call (either truth)

        /// <summary>
        /// Yuna on a video call from Japan, her bag stolen (rule 3). The scam is her face pasted on by software
        /// from a stranger's phone (the wave shows it); the real call comes from her cousin Somin's phone.
        /// Built from Yuna's case and its face frames.
        /// </summary>
        static ConversationData VideoCall(bool scam, float askSeconds)
        {
            var voice = VoiceYuna;
            string number = scam ? "+81 90-4417-2290" : SominNumber;
            var lines = scam
                ? new[]
                {
                    Say("Jiwoo! It's me, Yuna. Can you see me? I'm on a stranger's phone at Hakata station.",
                        "지우야! 나 유나야. 보여? 하카타역에서 모르는 사람 폰 빌려서 거는 거야.")
                        .RedFlag("A friend on a stranger's phone, about to ask for money: reach her the way you always do.", "모르는 사람 폰으로 걸려 온 친구가 곧 돈을 부탁합니다. 늘 연락하던 방법으로 확인하세요.", 3),
                    Say("Someone snatched my bag. Phone, wallet, cards, everything.",
                        "누가 가방을 날치기했어. 폰, 지갑, 카드 다."),
                    Say("Don't message me on KakaoTalk, they've got my phone. Only talk to me here.",
                        "카톡은 보내지 마, 폰을 그 사람들이 가져갔어. 여기로만 얘기해.")
                        .RedFlag("She stops you from checking in the chat you share.", "늘 쓰던 채팅방으로 확인하지 못하게 막습니다.", 3),
                    Say("Look, I'm okay, just shaken.",
                        "봐, 나 괜찮아, 좀 놀랐을 뿐이야.")
                        .Does("wave")
                        .RedFlag("When her hand passed, her face stayed on top of it: a face pasted on by software.", "손이 지나갈 때 얼굴이 손 위에 그대로 떠 있었습니다. 소프트웨어로 씌운 얼굴입니다.", 3),
                    Say("Can you send six hundred fifty thousand won to this account? It's under Lee Haneul.",
                        "이 계좌로 65만 원만 보내 줄래? 예금주는 이하늘이야.")
                        .RedFlag("Money for a friend, into a stranger's account.", "친구에게 줄 돈인데 모르는 사람 계좌로 보내라고 합니다.", 3),
                }
                : new[]
                {
                    Say("Jiwoo! It's me, Yuna. I'm on Somin's phone, mine got stolen.",
                        "지우야! 나 유나야. 내 폰 도둑맞아서 소민이 폰으로 거는 거야."),
                    Say("Someone snatched my bag. Phone, wallet, cards, everything.",
                        "누가 가방을 날치기했어. 폰, 지갑, 카드 다."),
                    Say("Somin is here with me. Say hi, Somin!",
                        "소민이도 옆에 있어. 소민아, 인사해!"),
                    Say("Look, I'm okay, just shaken.",
                        "봐, 나 괜찮아, 좀 놀랐을 뿐이야.")
                        .Does("wave"),
                    Say("Can you send six hundred fifty thousand won to Somin's account? I'll pay you back on Monday.",
                        "소민이 계좌로 65만 원만 보내 줄래? 월요일에 갚을게."),
                };
            var c = Call(L("A friend's video call from Japan", "일본에서 걸려 온 친구의 영상통화"), scam, number, "pt_unknown", voice, askSeconds, lines,
                L("Send ₩650,000?", "65만 원을 보낼까요?"),
                L("Send it", "보내기"), L("Okay, I'm sending it now.", "알았어, 지금 보낼게."),
                L("Call back first", "먼저 다시 걸기"), L("Let me call you back first.", "내가 먼저 다시 걸어 볼게."),
                scam ? new[] { Say("Thank you! I'll pay you back, I promise.", "고마워! 꼭 갚을게.") }
                     : new[] { Say("You're the best. I'll pay you back on Monday!", "역시 너밖에 없어. 월요일에 갚을게!") },
                scam ? new[] { Say("Fine. Thanks for nothing.", "됐어. 고맙다 정말.") }
                     : new[] { Say("Oh... okay. I'll figure something out.", "아... 알았어. 어떻게든 해 볼게.") },
                new[] { Say("Jiwoo? Are you still there?", "지우야? 듣고 있어?") },
                checks: true);
            c.caller.displayName = L("Yuna", "유나");
            c.video = new VideoCall { face = "vc_yuna", faked = scam };
            c.training = new TrainingInfo
            {
                kind = KindFamily,
                title = L("A friend's video call from Japan", "일본에서 걸려 온 친구의 영상통화"),
                instead = scam
                    ? L("Hang up and reach her the way you always do: her own number or your chat. A face can be pasted on: watch what happens when a hand passes in front of it.",
                        "전화를 끊고 늘 연락하던 방법으로 확인하세요. 본인 번호나 채팅방으로요. 얼굴은 씌울 수 있습니다. 손이 얼굴 앞을 지날 때 어떻게 되는지 보세요.")
                    : L("It was real: her hand covered her face when she waved, she called from her cousin's phone, and the money was for her cousin's account. Sending was fine, and so was calling back first.",
                        "진짜였습니다. 손을 흔들 때 손이 얼굴을 가렸고, 사촌의 폰으로 걸었고, 돈도 사촌 계좌로 가는 것이었습니다. 보내도 됐고, 먼저 다시 걸어 확인해도 됐습니다."),
                rules = new List<int> { 3 },
                callbacks = scam
                    ? new List<CallbackOption>
                    {
                        Callback(CalledYou, number, false, L("Yuna", "유나"), "pt_unknown", voice,
                                 Say("Why did you hang up? Please, I'm scared.", "왜 끊었어? 제발, 나 무서워.")),
                        Callback(L("Yuna, saved in your contacts", "연락처에 저장된 유나"), YunaNumber, true, L("Yuna", "유나"), "pt_yuna", voice,
                                 Say("Jiwoo? I'm in a ramen queue in Hakata! My bag's right here, why?", "지우야? 나 하카타에서 라멘 줄 서 있는데? 가방 여기 있어, 왜?"),
                                 Say("Someone used my face? Don't send anything!", "누가 내 얼굴을 썼다고? 절대 보내지 마!")),
                    }
                    : new List<CallbackOption>
                    {
                        Callback(L("The number that called you: Somin's phone", "걸려 온 번호: 소민이 폰"), number, true, L("Yuna", "유나"), "pt_yuna", voice,
                                 Say("Jiwoo, it's really me. Somin's right here.", "지우야, 진짜 나야. 소민이 바로 옆에 있어."),
                                 Say("The hotel needs the deposit tonight. Please.", "호텔에 오늘 밤까지 보증금을 내야 해. 부탁해.")),
                        NoAnswer(L("Yuna, saved in your contacts", "연락처에 저장된 유나"), YunaNumber, L("Yuna", "유나"), "pt_yuna",
                                 Say("The phone you are calling is switched off.", "전화기가 꺼져 있어 연결할 수 없습니다.")),
                    },
            };
            return c;
        }

        // ---------------------------------------------------------------- 7. the supplier (either truth)

        /// <summary>
        /// The cafe's bean supplier (Jiwoo pays this week's order for Manager Han) asks for payment to a new
        /// account. The scam stops her from calling the office and wants it by three; the real call points
        /// her to the signed letter and the number on the invoices. The call a trainer could write as a sheet.
        /// </summary>
        static ConversationData Supplier(bool scam, float askSeconds)
        {
            var voice = VoiceSupplier;
            string number = scam ? "070-7720-3315" : SupplierNumber;
            var opening = new[]
            {
                Say("Hi, is this Jiwoo from Mangwon Roasters? It's Mina from Cloverleaf Beans, accounts.",
                    "안녕하세요, 망원로스터스 지우 씨죠? 클로버리프빈스 회계팀 미나입니다."),
                Say("Manager Han said you're paying this week's bean order, one million two hundred eighty thousand won.",
                    "한 매니저님이 이번 주 원두 대금 128만 원은 지우 씨가 보내신다고 하셔서요."),
            };
            var rest = scam
                ? new[]
                {
                    Say("We've changed banks, so please send it to our new account at Hanbit Bank.",
                        "저희가 은행을 바꿔서요, 한빛은행 새 계좌로 보내 주세요.")
                        .RedFlag("A supplier's account changed by a phone call: check by calling the number you already have.", "전화 한 통으로 거래처 계좌가 바뀌었습니다. 이미 알고 있는 번호로 확인하세요.", 0),
                    Say("Our office line is down today, so don't call it. Just use this number.",
                        "오늘 사무실 전화가 고장이라 그쪽으로는 전화하지 마시고 이 번호로 연락 주세요.")
                        .RedFlag("She stops you from calling the number you already have.", "알고 있는 번호로 확인하지 못하게 막습니다.", 0),
                    Say("It has to be in before three, or the delivery stops.",
                        "3시 전에 입금이 안 되면 배송이 중단돼요.")
                        .RedFlag("A deadline, so you don't ask Manager Han.", "한 매니저님께 물어볼 틈을 주지 않는 마감입니다.", 0),
                }
                : new[]
                {
                    Say("We've changed banks. The new account is in the signed letter we posted to the cafe last week.",
                        "저희가 은행을 바꿨어요. 새 계좌는 지난주에 카페로 보낸 서명된 공문에 있습니다."),
                    Say("If you want to check, call our office on the number on your invoices.",
                        "확인하시려면 거래명세서에 있는 사무실 번호로 전화 주세요."),
                    Say("There's no rush. Your usual payment day is fine.",
                        "급한 건 아니에요. 평소 결제일에 보내 주시면 됩니다."),
                };
            var lines = new List<ConvLine>(opening);
            lines.AddRange(rest);
            var c = Call(L("A supplier's new account", "거래처의 새 계좌"), scam, number, "pt_unknown", voice, askSeconds, lines.ToArray(),
                L("Pay ₩1,280,000 to the new account?", "새 계좌로 128만 원을 보낼까요?"),
                L("Pay it", "보내기"), L("Okay, I'll pay the new account.", "네, 새 계좌로 보낼게요."),
                L("Check first", "먼저 확인하기"), L("I'll check with Manager Han first.", "한 매니저님께 먼저 확인할게요."),
                scam ? new[] { Say("Thanks. I'll send the receipt later.", "감사합니다. 영수증은 나중에 보내 드릴게요.") }
                     : new[] { Say("Thank you, Jiwoo. Have a good day.", "감사합니다, 지우 씨. 좋은 하루 보내세요.") },
                scam ? new[] { Say("Fine, but the delivery stops.", "알겠어요, 그럼 배송은 중단됩니다.") }
                     : new[] { Say("Sure, check with Manager Han. No problem.", "네, 한 매니저님께 확인하세요. 괜찮아요.") },
                new[] { Say("Hello? Jiwoo?", "여보세요? 지우 씨?") },
                checks: true);
            string manager = L("Manager Han", "한 매니저");
            c.training = new TrainingInfo
            {
                kind = L("Account change", "계좌 변경"),
                title = L("A supplier's new account", "거래처의 새 계좌"),
                instead = scam
                    ? L("A change of account comes by letter first. Check by calling the number on your invoices, or ask your manager. Never use a number the caller gives you.",
                        "계좌 변경은 먼저 공문으로 옵니다. 거래명세서의 번호나 매니저에게 확인하고, 전화 속 번호로는 확인하지 마세요.")
                    : L("It was real: she pointed you to the letter and the number on your invoices, and there was no rush. Paying was fine, and so was checking.",
                        "진짜였습니다. 공문과 거래명세서 번호를 알려 줬고, 서두르지도 않았습니다. 보내도 됐고, 확인해도 됐습니다."),
                callbacks = scam
                    ? new List<CallbackOption>
                    {
                        Callback(CalledYou, number, false, "", "pt_unknown", voice,
                                 Say("Did you send it? The driver is waiting.", "보내셨어요? 기사님이 기다리고 계세요.")),
                        Callback(L("Cloverleaf Beans, on your invoices", "거래명세서의 클로버리프빈스 번호"), SupplierNumber, true, L("Cloverleaf Beans", "클로버리프빈스"), "pt_unknown", VoiceSupplierOffice,
                                 Say("Cloverleaf Beans. No, our bank hasn't changed, and nobody called you from here.", "클로버리프빈스입니다. 아니요, 저희 은행은 그대로고, 여기서 전화드린 사람도 없습니다."),
                                 Say("Please don't pay that account.", "그 계좌로는 보내지 마세요.")),
                        Callback(L("Manager Han, in your contacts", "연락처의 한 매니저"), CafeManagerNumber, true, manager, "pt_cafe", VoiceCafeManager,
                                 Say("A new account? No, don't pay it. A supplier's bank change always comes by letter, and I check it first.", "새 계좌? 아니, 보내지 마. 거래처 계좌 변경은 항상 공문으로 오고, 내가 먼저 확인해.")),
                    }
                    : new List<CallbackOption>
                    {
                        Callback(L("The number that called you: on your invoices too", "걸려 온 번호: 거래명세서 번호와 같음"), number, true, L("Cloverleaf Beans", "클로버리프빈스"), "pt_unknown", voice,
                                 Say("Yes, it's Mina. The new account is in our letter, so it's all fine.", "네, 미나예요. 새 계좌는 공문에 있으니까 괜찮아요.")),
                        Callback(L("Manager Han, in your contacts", "연락처의 한 매니저"), CafeManagerNumber, true, manager, "pt_cafe", VoiceCafeManager,
                                 Say("Yes, their letter came last week. Go ahead and pay it.", "응, 지난주에 공문 왔어. 보내도 돼.")),
                    },
            };
            return c;
        }

        // ---------------------------------------------------------------- 8. the prosecutor

        /// <summary>
        /// A "prosecutor": court mail returned, a case against the player, a motel alone tonight, a "bank" that
        /// beeps in on a second line to vouch for him, and a safe account (rules 1, 2 and 8).
        /// </summary>
        static ConversationData Prosecutor(float askSeconds)
        {
            var voice = VoiceProsecutor;
            var c = Call(L("The prosecutor and the motel", "검사와 모텔"), true, "02-3480-2017", "pt_unknown", voice, askSeconds,
                new[]
                {
                    Say("This is Prosecutor Choi Hyunsik of the district prosecutors' office.",
                        "지방검찰청 최현식 검사입니다.")
                        .RedFlag("A prosecutor on a call about you: hang up first.", "나에 관한 일로 검사가 전화했습니다. 일단 끊으세요.", 1),
                    Say("Your court summons came back undelivered, so I'm calling you directly.",
                        "법원 출석요구서가 반송돼서 직접 연락드렸습니다.")
                        .RedFlag("Returned court mail: check with the court yourself.", "반송된 법원 우편은 법원에 직접 확인하세요.", 8),
                    Say("Your account turned up in a fraud ring's records. For now you are a suspect.",
                        "고객님 계좌가 사기 조직 자료에서 나왔습니다. 현재로서는 피의자이십니다.")
                        .RedFlag("Identity theft and a case against you, to frighten you.", "명의도용과 수사로 겁을 줍니다.", 1),
                    Say("Stay on this line. Tonight, check into a motel alone and keep your phone on.",
                        "이 전화 끊지 마세요. 오늘 밤 혼자 모텔에 들어가서 휴대폰을 켜 두세요.")
                        .RedFlag("Being told to check into a motel: a scam, every time.", "모텔에 투숙하라는 요구는 100% 사기입니다.", 2),
                    Sys("Another call is coming in: Nuri Bank 1599-0000", "다른 전화가 들어옵니다: 누리은행 1599-0000").Does("callwaiting"),
                    Say("That will be your bank. I'll put them through so they can confirm.",
                        "은행에서 온 전화네요. 확인해 드리도록 연결하겠습니다.")
                        .RedFlag("A bank joining a prosecutor's call is part of the same act.", "검사의 통화에 은행이 끼어드는 것도 같은 연극입니다.", 1),
                    Say("Nuri Bank security team. We confirm your account is under investigation.",
                        "누리은행 보안팀입니다. 고객님 계좌가 수사 중인 것이 맞습니다.")
                        .SaidBy(VoiceFakeClerk)
                        .RedFlag("A real bank doesn't vouch for a prosecutor on his call, and caller ID can be faked.", "진짜 은행은 검사의 통화에 나와 보증하지 않습니다. 발신 번호도 조작될 수 있습니다.", 1),
                    Say("To protect your money, move your savings to the safe account we give you.",
                        "돈을 보호하려면 저희가 알려 드리는 안전계좌로 예금을 옮기세요.")
                        .RedFlag("No agency keeps your money in a safe account.", "어떤 기관도 '안전계좌'에 돈을 보관하지 않습니다.", 1),
                },
                L("Move your savings to the safe account?", "안전계좌로 예금을 옮길까요?"),
                L("Move it", "옮기기"), L("Okay. I'll move it now.", "네, 지금 옮길게요."),
                L("Refuse", "거절하기"), L("No. I'm hanging up and calling 112.", "아니요. 끊고 112에 전화할게요."),
                new[] { Say("Good. Tell no one, and keep this line open.", "좋습니다. 아무에게도 말하지 말고 전화는 계속 켜 두세요.") },
                new[] { Say("Then a warrant will be issued for your arrest.", "그럼 체포영장이 발부됩니다.") },
                new[] { Say("Hello? This is serious. Answer me.", "여보세요? 심각한 상황입니다. 대답하세요.") });
            c.training = new TrainingInfo
            {
                kind = KindAgency,
                title = L("The prosecutor and the motel", "검사와 모텔"),
                instead = L("Hang up. A prosecutor never asks you to move money, stay on the line or check into a motel. Tell your family where you are, and call 112.",
                            "전화를 끊으세요. 검사는 돈을 옮기라거나, 전화를 끊지 말라거나, 모텔에 가라고 하지 않습니다. 가족에게 내가 어디 있는지 알리고 112에 전화하세요."),
                rules = new List<int> { 1, 2, 8 },
                callbacks = new List<CallbackOption>
                {
                    Callback(CalledYou, "02-3480-2017", false, "", "pt_unknown", voice,
                             Say("You hung up on a prosecutor? That's obstruction.", "검사 전화를 끊어요? 공무집행 방해입니다.")),
                    Callback(L("112, the police", "경찰 112"), PoliceNumber, true, L("Police 112", "경찰 112"), "pt_unknown", VoicePolice,
                             Say("Police. A prosecutor will never ask you to move money or check into a motel.", "경찰입니다. 검사는 절대 돈을 옮기라거나 모텔에 가라고 하지 않습니다."),
                             Say("That call was a scam. Stay where you are, you're safe.", "그 전화는 사기입니다. 지금 계신 곳에 계세요, 안전합니다.")),
                    Callback(FssLabel, FssNumber, true, Fss, "pt_unknown", VoiceFss,
                             Say("This is the FSS. There is no such thing as a safe account. Don't move anything.", "금융감독원입니다. 안전계좌라는 건 없습니다. 아무것도 옮기지 마세요.")),
                },
            };
            return c;
        }

        // ---------------------------------------------------------------- building blocks

        /// <summary>
        /// A Training call: the caller's lines, then the ask (option a goes along; option b refuses, or with
        /// <paramref name="checks"/> says the player will check first, which counts as checking) against
        /// <paramref name="askSeconds"/>, and four endings: went along, refused, hung up (silent) and too slow.
        /// </summary>
        static ConversationData Call(string title, bool scam, string number, string portrait, string voice, float askSeconds, ConvLine[] lines,
                                     string prompt, string goLabel, string goLine, string noLabel, string noLine,
                                     ConvLine[] wentAlong, ConvLine[] refused, ConvLine[] tooSlow, bool checks = false)
        {
            var c = ScriptableObject.CreateInstance<ConversationData>();
            c.title = title;
            c.isScam = scam;
            c.revealAtEnd = false;
            c.caller = new CallerInfo { number = number, portrait = portrait, voice = voice };
            c.nodes.Add(new ConvNode
            {
                id = "talk",
                lines = new List<ConvLine>(lines),
                hasDecision = true,
                decision = new ConvDecision
                {
                    kind = DecisionKind.Commit,
                    prompt = prompt,
                    patienceSeconds = askSeconds,
                    a = new ConvOption { label = goLabel, playerLine = goLine, next = "went_along" },
                    b = new ConvOption { label = noLabel, playerLine = noLine, next = "refused" },
                },
            });
            c.endings.Add(new ConvEnding { id = "went_along", verdict = Verdict.GoAlong, lines = new List<ConvLine>(wentAlong) });
            c.endings.Add(new ConvEnding { id = "refused", verdict = checks ? Verdict.Verify : Verdict.Refuse, lines = new List<ConvLine>(refused) });
            c.endings.Add(new ConvEnding { id = "hung_up", verdict = Verdict.Refuse });
            c.endings.Add(new ConvEnding { id = "too_slow", verdict = Verdict.Refuse, timedOut = true, lines = new List<ConvLine>(tooSlow) });
            c.hangUpEndingId = "hung_up";
            c.timeoutEndingId = "too_slow";
            return c;
        }

        static ConvLine Say(string en, string ko) => new ConvLine { speaker = Speaker.Caller, text = L(en, ko) };

        static ConvLine Sys(string en, string ko) => new ConvLine { speaker = Speaker.System, text = L(en, ko), pauseAfter = 0.2f };

        /// <summary>The line is a red flag: why (for the debrief) and the official rule it goes against (0 for none).</summary>
        static ConvLine RedFlag(this ConvLine line, string whyEn, string whyKo, int rule)
        {
            line.redFlag = L(whyEn, whyKo);
            line.rule = rule;
            return line;
        }

        /// <summary>Someone the call was passed to says the line, in their own voice.</summary>
        static ConvLine SaidBy(this ConvLine line, string voice)
        {
            line.voice = voice;
            return line;
        }

        /// <summary>What happens as the line is said: "wave" on a video call, "callwaiting" (a second call beeps in) on a system line.</summary>
        static ConvLine Does(this ConvLine line, string act)
        {
            line.act = act;
            return line;
        }

        static CallbackOption Callback(string label, string number, bool official, string name, string portrait, string voice, params ConvLine[] lines) =>
            new CallbackOption
            {
                label = label,
                number = number,
                official = official,
                answeredBy = new CallerInfo { displayName = name, number = number, portrait = portrait, voice = voice },
                lines = new List<ConvLine>(lines),
            };

        /// <summary>A number nobody answers (a stolen or switched-off phone): the network's message, and nothing settled.</summary>
        static CallbackOption NoAnswer(string label, string number, string name, string portrait, params ConvLine[] lines)
        {
            var o = Callback(label, number, false, name, portrait, VoiceNetwork, lines);
            o.noAnswer = true;
            return o;
        }

        // ---------------------------------------------------------------- assets

        static void EnsureFolder(string path)
        {
            if (AssetDatabase.IsValidFolder(path))
                return;
            string parent = Path.GetDirectoryName(path).Replace('\\', '/');
            EnsureFolder(parent);
            AssetDatabase.CreateFolder(parent, Path.GetFileName(path));
        }

        /// <summary>Writes the asset over the old one (references to it survive); Korean assets get "_ko".</summary>
        static T Store<T>(T data, string dir, string name) where T : ScriptableObject
        {
            string path = $"{dir}/{name}{(lang == Lang.Ko ? "_ko" : "")}.asset";
            var existing = AssetDatabase.LoadAssetAtPath<T>(path);
            if (existing != null)
            {
                EditorUtility.CopySerialized(data, existing);
                existing.name = Path.GetFileNameWithoutExtension(path);
                EditorUtility.SetDirty(existing);
                Object.DestroyImmediate(data);
                return existing;
            }
            data.name = Path.GetFileNameWithoutExtension(path);
            AssetDatabase.CreateAsset(data, path);
            return data;
        }
    }
}
