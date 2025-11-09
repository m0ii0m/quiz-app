<script setup>
import { ref, onMounted } from 'vue';
import QuestionDisplay from '../components/QuestionDisplay.vue';
import quizApiService from '@/services/QuizApiService';
import participationStorageService from '@/services/ParticipationStorageService';
import { useRouter } from 'vue-router';
import HeaderDisplay from '@/components/HeaderDisplay.vue';
import DebugService from '@/services/DebugService';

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
      DebugService.log('Registered scores:', registeredScores.value);
      DebugService.log('Total number of questions:', totalNumberOfQuestion.value);
    } else {
      DebugService.error('Failed to load quiz info');
    }
  } catch (error) {
    DebugService.error('Error loading quiz info:', error);
  }
};

const loadQuestionByPosition = async (position) => {
  try {
    const response = await quizApiService.getQuestionByPosition(position);
    if (response && response.status === 200) {
      currentQuestion.value = response.data;
      DebugService.log('Loaded question:', currentQuestion.value);
      currentQuestionPosition.value = position;
    } else {
      DebugService.error('Failed to load question');
    }
  } catch (error) {
    DebugService.error('Error loading question:', error);
  }
};

const answerClickedHandler = async (answer) => {
  if (isAnswering.value) {
    DebugService.log('Answer is being processed, please wait...');
    return; // Ignore les clics si une réponse est déjà en cours de traitement
  }

  isAnswering.value = true; // Définir l'état de chargement à true

  DebugService.log(`Answer selected: ${answer}`);
  answers.value.push(answer);
  if (currentQuestion.value.possibleAnswers[answer - 1].isCorrect) {
    currentScore.value++;
    DebugService.log('Correct answer! Current score:', currentScore.value);
  } else {
    DebugService.log('Incorrect answer. Current score remains:', currentScore.value);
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
  DebugService.log('Participation data to send:', participationsData);
  quizApiService.postParticipation(participationsData).then((response) => {
    DebugService.log(response);
  });
  DebugService.log('Quiz ended');
  router.push('/end-quiz');
};

onMounted(() => {
  DebugService.log('Questions Manager mounted');
  loadQuizInfo();
  loadQuestionByPosition(currentQuestionPosition.value);
});
</script>

<template>
  <div class="question-manager-container">
    <h1>Question {{ currentQuestionPosition }} / {{ totalNumberOfQuestion }}</h1>
    <QuestionDisplay
      :currentQuestion="currentQuestion"
      :is-answering="isAnswering"
      @answer-selected="answerClickedHandler"
    />
  </div>
</template>

<style scoped>
.question-manager-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 20px;
  text-align: center;
}

h1 {
  font-family: 'Creepster', cursive;
  color: var(--color-heading);
  font-size: 3em;
  margin-bottom: 20px;
}
</style>
