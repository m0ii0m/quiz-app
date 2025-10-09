<script setup>
import { ref, onMounted } from 'vue';
import quizApiService from '@/services/QuizApiService';

const registeredScores = ref([]);

onMounted(async () => {
  console.log('Questions page mounted');
});
</script>

<style></style>
;

<template>
  <h1>QUESTIONS</h1>
</template>
