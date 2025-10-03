<script setup>
import { ref, onMounted } from 'vue';
import quizApiService from '@/services/QuizApiService';

const registeredScores = ref([]);

onMounted(async () => {
  console.log('Home page mounted');
  try {
    //J'appelle le service
    const response = await quizApiService.getQuizInfo();
    //const response = await quizApiService.getQuestion(20251003162206); --- IGNORE --- Test

    //Vérfication si j'ai bien une réponse valable
    if (response && response.data) {
      registeredScores.value = response.data;
      console.log('MES DONNE DE QUIZ INFO', registeredScores.value);
    }
  } catch (error) {
    console.error('Error fetching quiz info:', error);
  }
});
</script>

<template>
  <h1>Home page</h1>
</template>
