# Calculator — Android uy vazifasi

Oddiy ko‘rinishdagi kalkulyator va `1677` kodi bilan ochiladigan fayl bo‘limi. Java, Android SDK; Android 8.0 va undan yangi versiyalar uchun.

## Ishlatish

1. Calculator ilovasida `1677` ni tering — maxfiy oyna darhol ochiladi.
2. Pastdagi **+ Fayl qo‘shish** tugmasini bosing.
3. Android fayl oynasidan **Downloads**, telefon xotirasi yoki mavjud boshqa manbani tanlang. Bir nechta faylni ham tanlash mumkin.
4. Fayl ilovaning ichki xotirasiga **nusxalanadi**; asl nusxa o‘z joyida qoladi.
5. Fayl ustiga bosing: video ko‘rish, eksport qilish yoki o‘chirish.
6. **Yopish**, orqaga qaytish yoki boshqa ilovaga o‘tish bo‘limni qulflaydi. Fayl tanlash/eksport oynasi ochiq paytda joriy amal tugatilishi mumkin.

### Video, o‘yin va xotira

- Telefonda qo‘llanadigan videolar ichki pleyerda ochiladi.
- APK, ZIP, o‘yin ma’lumotlari va boshqa fayllar saqlanadi. O‘yinlar bu ilova ichida ishlamaydi: APKni eksport qilib Android orqali o‘rnatish kerak. Windows EXE o‘yinlari Androidda ishlamaydi.
- Desktop — kompyuter papkasi. Undagi fayllarni USB orqali telefonning Downloads papkasiga ko‘chiring, so‘ng `+` bilan tanlang. Android fayl tanlovchisi ulangan USB xotirani ham ko‘rsatishi mumkin.
- Fayl soni yoki hajmiga dasturiy limit qo‘yilmagan. Qurilmadagi bo‘sh xotira va fayl manbasi imkoniyati chegaralaydi. Nusxalash uchun qo‘shimcha joy kerak.
- `1677` oddiy yashirin kirish kodi, kuchli shifrlash emas. Fayllar Android ilovasining yopiq papkasida saqlanadi, alohida shifrlanmaydi. Skrinshot va tizim zaxiralashi o‘chirilgan.
- Ilovani o‘chirish yoki uning ma’lumotlarini tozalash ichki fayllarni ham yo‘qotadi. Kerakli fayllarni avval eksport qiling.

## Android Studio

1. Ushbu `Calculator` papkasini **Open** orqali oching.
2. Gradle JDK sifatida **JDK 17** tanlang; SDK Platform 34 va Build Tools 34.0.0 o‘rnating.
3. Gradle Sync tugashini kuting va **Run ▶** bosing.
4. APK: **Build → Build APK(s)** yoki terminalda `./gradlew assembleDebug` (Windows: `gradlew.bat assembleDebug`).
5. Natija: `app/build/outputs/apk/debug/app-debug.apk`.

## GitHubga joylashtirish

1. GitHubda `Calculator` nomli yangi repository oching.
2. Android Studio: **VCS → Enable Version Control Integration → Git**.
3. **Git → GitHub → Share Project on GitHub**, akkauntingizga kiring va loyiha fayllarini push qiling. Yoki yangi repository manzilini Git remote sifatida qo‘shing.
4. `local.properties`, `.gradle`, `build` papkalari `.gitignore` tufayli yuborilmaydi.
5. **Actions → Build Calculator APK** jarayoni APKni avtomatik yig‘adi. Tugagach **Artifacts → Calculator-APK** dan yuklab oling.

GitHubga joylashning o‘zi ilovani telefonga o‘rnatmaydi. APKni yuklab olib telefonga o‘rnatish yoki Android Studio orqali Run qilish kerak.

## Tuzilishi

- `MainActivity.java`: kalkulyator, fayl tanlash, nusxalash, eksport va ro‘yxat.
- `Calculation.java`: amallar ustuvorligi bilan hisoblash.
- `VaultProvider.java`: ichki videolar uchun faqat o‘qishga mo‘ljallangan content provider.
- `VideoActivity.java`: video pleyer.
- `.github/workflows/android.yml`: GitHub Actions APK yig‘ish.
