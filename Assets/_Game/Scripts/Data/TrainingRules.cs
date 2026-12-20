namespace DontCallMe.Data
{
    /// <summary>
    /// The ten rules for avoiding voice phishing that the Financial Services Commission and the Financial
    /// Supervisory Service published on 10 February 2026 ("보이스피싱 피해예방 10계명"). Every Training call
    /// is built on them. The Korean is the official wording; in English the debrief shows it under the
    /// translation.
    /// </summary>
    public static class TrainingRules
    {
        public const int Count = 10;

        static readonly string[] English =
        {
            "A call about identity theft or an investigation: hang up first.",
            "Told to check into a motel: a scam, every time.",
            "Even family can be faked with AI: hang up and check directly.",
            "Told to repay a loan into someone else's account: a scam.",
            "Asked for a deposit or guarantee money to get a loan: ignore it.",
            "Told to delete or install an app: refuse firmly.",
            "Never click an unclear link.",
            "Court mail returned: check with the court directly.",
            "A card you never applied for: hang up first.",
            "When worried, sign up for the Safe Block Service.",
        };

        static readonly string[] Korean =
        {
            "명의도용, 수사 전화는 일단 끊기",
            "모텔 투숙 요구는 100% 사기",
            "가족도 AI 조작 의심, 일단 끊고 직접 확인",
            "타인 계좌로 대출금 상환 요구는 사기",
            "대출용 공탁금·보증금 요구는 무시",
            "앱 삭제, 설치 지시는 단호히 거절",
            "불분명한 링크(URL) 절대 클릭 금지",
            "법원등기 반송 연락은 법원에 직접 확인",
            "신청 안 한 카드는 일단 전화 끊기",
            "불안할 땐 '안심차단서비스' 가입",
        };

        public static bool Valid(int rule) => rule >= 1 && rule <= Count;

        /// <summary>The rule in the current language.</summary>
        public static string Text(int rule) => !Valid(rule) ? "" : Loc.Ko ? Korean[rule - 1] : English[rule - 1];

        /// <summary>The official Korean wording (shown under the English).</summary>
        public static string Official(int rule) => Valid(rule) ? Korean[rule - 1] : "";
    }
}
