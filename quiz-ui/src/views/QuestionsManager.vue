<script setup>
import { ref, onMounted } from 'vue';
import QuestionDisplay from '../components/QuestionDisplay.vue';
import quizApiService from '@/services/QuizApiService';
import { useRouter } from 'vue-router';

const currentQuestion = ref(null);
const currentQuestionPosition = ref(1);
const totalNumberOfQuestion = ref();
const registeredScores = ref([]);
const router = useRouter();

const loadQuizInfo = async () => {
  try {
    const response = await quizApiService.getQuizInfo();
    if (response && response.status === 200) {
      registeredScores.value = response.data.scores;
      totalNumberOfQuestion.value = response.data.size;
      console.log('Registered scores:', registeredScores.value);
      console.log('Total number of questions:', totalNumberOfQuestion.value);
    } else {
      console.error('Failed to load quiz info');
    }
  } catch (error) {
    console.error('Error loading quiz info:', error);
  }
};

const loadQuestionByPosition = async (position) => {
  try {
    const response = await quizApiService.getQuestionByPosition(position);
    if (response && response.status === 200) {
      currentQuestion.value = response.data;
      console.log('Loaded question:', currentQuestion.value);
    } else {
      console.error('Failed to load question');
    }
  } catch (error) {
    console.error('Error loading question:', error);
  }
};

const answerClickedHandler = async (answer) => {
  console.log(`Answer selected: ${answer}`);
  if (currentQuestionPosition.value < totalNumberOfQuestion.value) {
    currentQuestionPosition.value++;
    await loadQuestionByPosition(currentQuestionPosition.value);
  } else {
    endQuiz();
  }
};

const endQuiz = () => {
  console.log('Quiz ended');
  router.push('/');
};

onMounted(() => {
  console.log('Questions Manager mounted');
  loadQuizInfo();
  loadQuestionByPosition(currentQuestionPosition.value);
});
</script>

<template>
  <h1>Question {{ currentQuestionPosition }} / {{ totalNumberOfQuestion }}</h1>
  <QuestionDisplay :currentQuestion="currentQuestion" @answer-selected="answerClickedHandler" />
</template>
