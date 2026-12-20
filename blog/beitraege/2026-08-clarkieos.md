---
titel: ClarkieOS: ein Betriebssystem in Assembly
datum: 2026-08
tags: Eigenbau, NASM, x86
---
ClarkieOS ist ein komplett eigenes Betriebssystem für x86-PCs, geschrieben in reinem Assembly:
eigener Bootloader, eigener Kernel, eigene Treiber und ein TCP/IP-Stack, der wirklich ins
Internet kommt.

<!-- mehr -->

Version 2 startet in QEMU und spricht mit dem eigenen Netzwerkstack HTTP. Danach kam der
schwierigste Teil: ein TLS-1.2-Client, ebenfalls in Assembly. SHA-256, HMAC, AES-GCM und
X25519 sind selbst geschrieben und werden beim Start gegen die offiziellen Testvektoren geprüft.
Damit kann ClarkieOS HTTPS-Seiten abrufen und in einem eigenen kleinen Browser anzeigen.

Version 3 bringt eine grafische Oberfläche mit 1024 × 768 Bildpunkten. Ehrlich gesagt: CSS kann
dieser Browser nur in Ansätzen, JavaScript gar nicht. Für den Lerneffekt war das egal.
