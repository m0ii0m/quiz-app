<script setup>
import DebugService from '@/services/DebugService';

const props = defineProps({
  currentQuestion: Object,
  isAnswering: Boolean
});

const emit = defineEmits(['answer-selected']);

DebugService.log('Received currentQuestion:', props.currentQuestion);
</script>

<template>
  <div v-if="currentQuestion">
    <h1>{{ currentQuestion.title }}</h1>
    <p>{{ currentQuestion.text }}</p>
    <img v-if="currentQuestion.image" :src="currentQuestion.image" style="width: 300px; height: 200px; object-fit: cover;" /><br></br>
    <a :disabled="isAnswering" @click="emit('answer-selected', 1)">{{ currentQuestion.possibleAnswers[0].text }}</a><br></br>
    <a :disabled="isAnswering" @click="emit('answer-selected', 2)">{{ currentQuestion.possibleAnswers[1].text }}</a><br></br>
    <a v-if="currentQuestion.possibleAnswers[2]" :disabled="isAnswering" @click="emit('answer-selected', 3)">{{ currentQuestion.possibleAnswers[2].text }}</a><br></br>
    <a v-if="currentQuestion.possibleAnswers[3]" :disabled="isAnswering" @click="emit('answer-selected', 4)">{{ currentQuestion.possibleAnswers[3].text }}</a>
  </div>
  <div v-else>
    <p>Loading question...</p>
  </div>
</template>
