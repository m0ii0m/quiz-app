<script setup>
import { ref, onMounted } from 'vue';
import quizApiService from '@/services/QuizApiService';
import ScoreBoard from '@/components/ScoreBoard.vue';
import DebugService from '@/services/DebugService';

const registeredScores = ref([]);

onMounted(async () => {
  DebugService.log('Home page mounted');
  try {
    const response = await quizApiService.getQuizInfo();
    if (response && response.data) {
      registeredScores.value = response.data.scores;
      DebugService.log('getQuizInfo()', registeredScores.value);
    }
  } catch (error) {
    DebugService.error('Error fetching quiz info:', error);
  }
});
</script>

<template>
  <div class="home-container">
    <h1>Welcome to the Spooky Quiz!</h1>
    <p>Êtes-vous prêt à tester vos connaissances sur des sujets effrayants ?</p>
    <router-link to="/new-quiz" class="start-quiz-link">Démarrer le quiz !</router-link>
    <ScoreBoard :scores="registeredScores" />
  </div>
</template>

<style scoped>
.home-container {
  text-align: center;
  padding: 50px;
}

h1 {
  font-size: 3em;
  margin-bottom: 20px;
}

p {
  font-size: 1.2em;
  margin-bottom: 30px;
}

.start-quiz-link {
  display: inline-block;
  padding: 15px 30px;
  background-color: #ff7f00;
  color: #1a1a1a;
  font-family: 'Creepster', cursive;
  font-size: 1.5em;
  text-decoration: none;
  border-radius: 5px;
  transition: background-color 0.3s;
}

.start-quiz-link:hover {
  background-color: #9b59b6;
  color: #fff;
}
</style>
