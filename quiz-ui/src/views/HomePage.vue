<script setup>
import { ref, onMounted } from 'vue';
import quizApiService from '@/services/QuizApiService';

const registeredScores = ref([]);

onMounted(async () => {
  console.log('Home page mounted');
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
</script>

<style></style>
;

<template>
  <h1>Home page</h1>
  <ul>
    <li v-for="scoreEntry in registeredScores" v-bind:key="scoreEntry.playerName">
      {{ scoreEntry.playerName }} - {{ scoreEntry.score }}
    </li>
  </ul>
  <router-link to="/new-quiz">Démarrer le quiz !</router-link>
</template>
