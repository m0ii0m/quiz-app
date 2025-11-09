<script setup>
import DebugService from '@/services/DebugService';

const props = defineProps({
  currentQuestion: Object,
  isAnswering: Boolean,
});

const emit = defineEmits(['answer-selected']);

DebugService.log('Received currentQuestion:', props.currentQuestion);
</script>

<template>
  <div class="question-display-container">
    <div v-if="currentQuestion" class="question-content">
      <div class="question-header">
        <h2>{{ currentQuestion.title }}</h2>
        <p>{{ currentQuestion.text }}</p>
      </div>
      <img v-if="currentQuestion.image" :src="currentQuestion.image" alt="Question image" />
      <div class="answers">
        <a
          v-for="(answer, index) in currentQuestion.possibleAnswers"
          :key="index"
          :class="{ disabled: isAnswering }"
          @click="!isAnswering && emit('answer-selected', index + 1)"
        >
          {{ answer.text }}
        </a>
      </div>
    </div>
    <div v-else class="loading">
      <p>Loading question...</p>
    </div>
  </div>
</template>

<style scoped>
.question-display-container {
  width: 100%;
  max-width: 800px;
  min-height: 500px; /* Hauteur fixe */
  display: flex;
  flex-direction: column;
  justify-content: space-between; /* Espace les éléments verticalement */
  background-color: #2c2c2c;
  border: 2px solid var(--color-border);
  border-radius: 10px;
  padding: 20px;
  box-shadow: 0 0 15px rgba(0, 0, 0, 0.5);
}

.question-content {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.question-header {
  min-height: 100px; /* Hauteur minimale pour le titre/texte */
  margin-bottom: 15px;
}

h2 {
  font-family: 'Creepster', cursive;
  color: var(--color-heading);
  font-size: 2em;
}

p {
  color: var(--color-text);
  font-size: 1.1em;
}

img {
  display: block;
  margin: 0 auto 15px auto;
  max-width: 100%;
  max-height: 200px;
  object-fit: contain; /* Changed from 'cover' to 'contain' */
  border-radius: 5px;
}

.answers {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin-top: auto; /* Pousse les réponses vers le bas */
}

a {
  display: block;
  padding: 15px;
  background-color: #333;
  border: 1px solid var(--color-border-hover);
  color: var(--color-text);
  text-decoration: none;
  border-radius: 5px;
  transition: all 0.3s;
  cursor: pointer;
}

a:hover {
  background-color: var(--color-border-hover);
  color: var(--vt-c-white);
}

a.disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.loading {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  font-size: 1.5em;
  color: var(--color-text);
}
</style>
