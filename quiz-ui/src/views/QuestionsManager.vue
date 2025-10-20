<script setup>
import { ref, onMounted } from 'vue';
import QuestionDisplay from '../components/QuestionDisplay.vue';
import quizApiService from '@/services/QuizApiService';
import participationStorageService from '@/services/ParticipationStorageService';
import { useRouter } from 'vue-router';
import HeaderDisplay from '@/components/HeaderDisplay.vue';

const currentQuestion = ref(null);
const currentQuestionPosition = ref(1);
const totalNumberOfQuestion = ref();
const registeredScores = ref([]);
const answers = ref([]);
const currentScore = ref(0);
const router = useRouter();
const isAnswering = ref(false);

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
      currentQuestionPosition.value = position;
    } else {
      console.error('Failed to load question');
    }
  } catch (error) {
    console.error('Error loading question:', error);
  }
};

const answerClickedHandler = async (answer) => {
  if (isAnswering.value) {
    console.log('Answer is being processed, please wait...');
    return; // Ignore les clics si une réponse est déjà en cours de traitement
  }

  isAnswering.value = true; // Définir l'état de chargement à true

  console.log(`Answer selected: ${answer}`);
  answers.value.push(answer);
  if (currentQuestion.value.possibleAnswers[answer - 1].isCorrect) {
    currentScore.value++;
    console.log('Correct answer! Current score:', currentScore.value);
  } else {
    console.log('Incorrect answer. Current score remains:', currentScore.value);
  }
  if (currentQuestionPosition.value < totalNumberOfQuestion.value) {
    await loadQuestionByPosition(currentQuestionPosition.value + 1);
  } else {
    endQuiz();
  }

  isAnswering.value = false; // Définir l'état de chargement à false après le traitement
};

const endQuiz = () => {
  participationStorageService.saveParticipationScore(currentScore.value);
  const participationsData = {
    playerName: participationStorageService.getPlayerName(),
    answers: answers.value,
  };
  console.log('Participation data to send:', participationsData);
  quizApiService.postParticipation(participationsData).then((response) => {
    console.log(response);
  });
  console.log('Quiz ended');
  router.push('/end-quiz');
};

onMounted(() => {
  console.log('Questions Manager mounted');
  loadQuizInfo();
  loadQuestionByPosition(currentQuestionPosition.value);
});
</script>

<template>
  <HeaderDisplay />
  <h1>Question {{ currentQuestionPosition }} / {{ totalNumberOfQuestion }}</h1>
  <QuestionDisplay
    :currentQuestion="currentQuestion"
    :is-answering="isAnswering"
    @answer-selected="answerClickedHandler"
  />
</template>
