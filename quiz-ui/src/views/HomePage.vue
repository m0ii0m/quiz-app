<script setup>
import { ref, onMounted } from 'vue';
import quizApiService from '@/services/QuizApiService';
import ScoreBoard from '@/components/ScoreBoard.vue';
import HeaderDisplay from '@/components/HeaderDisplay.vue';
import DebugService from '@/services/DebugService';

const registeredScores = ref([]);

onMounted(async () => {
  DebugService.log('Home page mounted');
  try {
    //J'appelle le service
    const response = await quizApiService.getQuizInfo();

    //Vérfication si j'ai bien une réponse valable
    if (response && response.data) {
      registeredScores.value = response.data.scores;
      DebugService.log('getQuizInfo()', registeredScores.value);
    }
  } catch (error) {
    DebugService.error('Error fetching quiz info:', error);
  }
});
</script>

<style></style>
;

<template>
  <HeaderDisplay />
  <h1>Home page</h1>
  <ScoreBoard :scores="registeredScores" />
  <router-link to="/new-quiz">Démarrer le quiz !</router-link>
</template>
