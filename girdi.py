"""Klavye girdisi: hangi tuş hangi yön, ve hızlı basılan tuşların sırası."""

import pygame

from oyun import YUKARI, ASAGI, SOLA, SAGA, ters_mi

# Ok tuşları ve WASD aynı işi yapar.
TUS_YONU = {
    pygame.K_UP: YUKARI, pygame.K_w: YUKARI,
    pygame.K_DOWN: ASAGI, pygame.K_s: ASAGI,
    pygame.K_LEFT: SOLA, pygame.K_a: SOLA,
    pygame.K_RIGHT: SAGA, pygame.K_d: SAGA,
}


class YonKuyrugu:
    """Bir adım bitmeden arka arkaya basılan tuşları sıraya dizer.

    Kuyruk olmazsa şu olur: sağa giderken çabucak 'yukarı' sonra 'sola' bassan,
    ikincisi birinciyi ezer ve yılan kendi içine dönüp ölür. Kuyrukta her adımda
    bir tuş uygulanır, o yüzden yılan önce yukarı, sonra sola gider."""

    def __init__(self, en_fazla=2):
        self.en_fazla = en_fazla
        self.liste = []

    def ekle(self, yon, mevcut):
        """yon: basılan yön, mevcut: yılanın şu anki yönü."""
        son = self.liste[-1] if self.liste else mevcut
        if yon == son or ters_mi(yon, son):
            return                         # aynı yön ya da geriye dönüş: yok say
        if len(self.liste) < self.en_fazla:
            self.liste.append(yon)

    def al(self):
        """Sıradaki yönü verir (yoksa None)."""
        return self.liste.pop(0) if self.liste else None

    def temizle(self):
        self.liste.clear()
