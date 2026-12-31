# Targhe per Android (versione di prova)

App autonoma: usa la telecamera del telefono, senza computer né Internet. Stessi modelli e stesse regole della versione per computer. Android 9 o successivo.

- **Telecamera:** legge le targhe inquadrate. "Prova con una foto" ne legge una dalla galleria, senza registrare nulla.
- **Archivio:** targhe autorizzate o bloccate, con scadenza. Importa ed esporta lo stesso CSV della versione per computer.
- **Passaggi:** ultimi 3 giorni, solo testo, senza foto.
- **Cancello:** facoltativo, con lo stesso relè di rete. L'apertura automatica è spenta finché non la si attiva, e vale solo con l'app aperta sulla scheda Telecamera.

Rispetto alla versione per computer mancano la telecamera RTSP, MQTT e la pagina web. Per un uso continuo al cancello va usata quella.

## Compilare

Servono JDK 17 o successivo, Gradle 8.14 e l'SDK Android 35 (variabile `ANDROID_HOME`), oppure Android Studio.

```
gradle :nucleo:test          prove delle regole, sul computer
gradle :app:assembleDebug    APK in app/build/outputs/apk/debug
```

La prima compilazione scarica i modelli (circa 11 MB) e ne controlla l'impronta.

L'APK è firmato con la chiave di prova del computer che lo compila: per passare a un APK compilato altrove bisogna disinstallare il precedente, e l'archivio si perde. Prima esportarlo in CSV.

## Prove

Sulle stesse 40 immagini il lettore dà le stesse targhe della versione per computer. Su un emulatore Android 11 sono stati provati la lettura di una foto, l'archivio e il pulsante del cancello con un relè simulato. Non ancora provata su un telefono vero né con la telecamera puntata su una targa.
