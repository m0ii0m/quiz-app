<script setup>
import { ref, onMounted } from 'vue';
import quizApiService from '@/services/QuizApiService';
import participationStorageService from '@/services/ParticipationStorageService';
import { useRouter } from 'vue-router';
import HeaderDisplay from '@/components/HeaderDisplay.vue';
import DebugService from '@/services/DebugService';

const router = useRouter();
const registeredScores = ref([]);
const username = ref('');

onMounted(async () => {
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
  // on stocke le nom + on réinitialise un éventuel score précédent
  participationStorageService.savePlayerName(name);
  participationStorageService.saveParticipationScore(null);

  router.push('/questions');
}
</script>

<style></style>
;

<template>
  <HeaderDisplay />
  <h1>New Quiz</h1>

  <div class="container mt-4" style="max-width: 400px">
    <!-- Label pour le nom du joueur -->
    <p class="form-label">Nom du joueur</p>

    <!-- Champ texte -->
    <input
      type="text"
      class="form-control mb-3"
      v-model="username"
      placeholder="Entrez votre nom"
    />

    <!-- Bouton pour démarrer le quiz -->
    <button class="btn btn-primary w-100" @click="launchNewQuiz">Démarrer le quiz</button>
  </div>
</template>
