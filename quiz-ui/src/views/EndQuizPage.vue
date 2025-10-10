<script setup>
import { ref, onMounted } from 'vue';
import participationStorageService from '@/services/ParticipationStorageService';
import quizApiService from '@/services/QuizApiService';
import { useRouter } from 'vue-router';

const router = useRouter();
const score = ref(null);
const registeredScores = ref([]);

onMounted(async () => {
  score.value = participationStorageService.getParticipationScore();
  try {
    //J'appelle le service
    const response = await quizApiService.getQuizInfo();

    //Vérfication si j'ai bien une réponse valable
    if (response && response.data) {
      registeredScores.value = response.data.scores;
      console.log('getQuizInfo()', registeredScores.value);
    }
  } catch (error) {
    console.error('Error fetching quiz info:', error);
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
      <h2>Votre score : {{ score }}</h2>
    </div>

    <div class="participations-section">
      <h3>Historique des participations :</h3>
      <ul>
        <li
          v-for="scoreEntry in registeredScores"
          v-bind:key="scoreEntry.playerName"
          :style="{
            color:
              scoreEntry.playerName === participationStorageService.getPlayerName()
                ? 'red'
                : 'black',
          }"
        >
          {{ scoreEntry.playerName }} - {{ scoreEntry.score }}
        </li>
      </ul>
    </div>

    <button class="btn btn-primary" @click="goToHomePage">Retour à la page d'accueil</button>
  </div>
</template>

<style></style>
