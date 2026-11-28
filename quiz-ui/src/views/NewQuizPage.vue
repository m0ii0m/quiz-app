<script setup>
import { ref, onMounted } from 'vue';
import participationStorageService from '@/services/ParticipationStorageService';
import { useRouter } from 'vue-router';
import DebugService from '@/services/DebugService';

const router = useRouter();
const username = ref('');

onMounted(() => {
  DebugService.log('New Quiz Page mounted');
  username.value = participationStorageService.getPlayerName();
  DebugService.log('getPlayerName()', username.value);
});

function launchNewQuiz() {
  const name = username.value.trim();
  if (!name) {
    alert('Veuillez entrer votre nom !');
    return;
  }
  DebugService.log('Launch new quiz with', username.value);
  participationStorageService.savePlayerName(name);
  participationStorageService.saveParticipationScore(null);

  router.push('/questions');
}
</script>

<template>
  <div class="new-quiz-container">
    <h1>Préparez-vous pour le Quiz</h1>
    <div class="form-container">
      <label for="username">Nom du joueur</label>
      <input
        id="username"
        type="text"
        v-model="username"
        maxlength="30"
        placeholder="Entrez votre nom de monstre"
      />
      <button @click="launchNewQuiz">Démarrer le quiz</button>
    </div>
  </div>
</template>

<style scoped>
.new-quiz-container {
  text-align: center;
  padding: 50px;
}

h1 {
  font-size: 2.5em;
  margin-bottom: 30px;
}

.form-container {
  max-width: 400px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

label {
  font-size: 1.2em;
  color: var(--color-heading);
}

input {
  padding: 15px;
  font-size: 1em;
  border-radius: 5px;
}

button {
  padding: 15px 30px;
  font-size: 1.5em;
  border-radius: 5px;
}
</style>
