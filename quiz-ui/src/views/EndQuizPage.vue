<script setup>
import { ref, onMounted } from 'vue';
import participationStorageService from '@/services/ParticipationStorageService';
import quizApiService from '@/services/QuizApiService';
import { useRouter } from 'vue-router';
import ScoreBoard from '@/components/ScoreBoard.vue';
import DebugService from '@/services/DebugService';

const router = useRouter();
const score = ref(null);
const registeredScores = ref([]);
const currentPlayerRank = ref(null);
const currentPlayerName = ref(participationStorageService.getPlayerName());

onMounted(async () => {
  score.value = participationStorageService.getParticipationScore();
  try {
    //J'appelle le service
    const response = await quizApiService.getQuizInfo();

    //Vérfication si j'ai bien une réponse valable
    if (response && response.data) {
      registeredScores.value = response.data.scores;

      const playerIndex = registeredScores.value.findIndex(
        (scoreEntry) => scoreEntry.playerName === currentPlayerName.value
      );

      if (playerIndex !== -1) {
        currentPlayerRank.value = playerIndex + 1;
      }

      DebugService.log('getQuizInfo()', registeredScores.value);
    }
  } catch (error) {
    DebugService.error('Error fetching quiz info:', error);
  }
});

function goToHomePage() {
  router.push('/');
}
</script>

<template>
  <div class="end-quiz-page">
    <h1>Fin du Quiz</h1>

    <div class="score-section">
      <h2 v-if="score !== null">Votre score : {{ score }}</h2>
      <h2 v-else>Votre score n'a pas pu être enregistré.</h2>
      <h3 v-if="currentPlayerRank > 1">Votre classement : {{ currentPlayerRank }}ème</h3>
      <h3 v-else-if="currentPlayerRank === 1">Votre classement : {{ currentPlayerRank }}er</h3>
    </div>

    <ScoreBoard :scores="registeredScores" :current-player-name="currentPlayerName" />

    <button @click="goToHomePage">Retour à la page d'accueil</button>
  </div>
</template>

<style scoped>
.end-quiz-page {
  text-align: center;
  padding: 50px;
}

h1,
h2,
h3 {
  color: var(--color-heading);
  font-family: 'Creepster', cursive;
}

h1 {
  font-size: 3em;
  margin-bottom: 20px;
}

h2 {
  font-size: 2em;
  color: var(--vt-c-purple);
}

.score-section {
  margin-bottom: 30px;
}

button {
  margin-top: 30px;
  padding: 15px 30px;
  font-size: 1.5em;
  border-radius: 5px;
}
</style>
