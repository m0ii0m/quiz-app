const PLAYER_NAME_KEY = 'playerName';
const PARTICIPATION_SCORE_KEY = 'participationScore';

export default {
  clear() {
    if (typeof window === 'undefined') return;
    window.localStorage.removeItem(PLAYER_NAME_KEY);
    window.localStorage.removeItem(PARTICIPATION_SCORE_KEY);
  },

  savePlayerName(playerName) {
    if (typeof window === 'undefined') return;
    window.localStorage.setItem(PLAYER_NAME_KEY, playerName ?? '');
  },

  getPlayerName() {
    if (typeof window === 'undefined') return '';
    return window.localStorage.getItem(PLAYER_NAME_KEY) ?? '';
  },

  saveParticipationScore(participationScore) {
    if (typeof window === 'undefined') return;
    // stringify to support numbers and objects
    window.localStorage.setItem(PARTICIPATION_SCORE_KEY, JSON.stringify(participationScore));
  },

  getParticipationScore() {
    if (typeof window === 'undefined') return null;
    const raw = window.localStorage.getItem(PARTICIPATION_SCORE_KEY);
    try {
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  },
};
