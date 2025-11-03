<script setup>
import { onMounted, ref } from 'vue';
import { useRouter, RouterLink } from 'vue-router';
import quizApiService from '@/services/QuizApiService';
import AdminHeader from '@/components/AdminHeader.vue';

const router = useRouter();
const loading = ref(false);
const questions = ref([]);
const errorMsg = ref('');

const totalQuestions = ref(0);

onMounted(async () => {
  const token = localStorage.getItem('token');
  if (!token) {
    router.push('/login');
    return;
  }
  await loadQuestions();
});

async function loadQuestions() {
  loading.value = true;
  errorMsg.value = '';
  try {
    const token = localStorage.getItem('token');
    /*
    const resp = await quizApiService.call('get', '/questions', null, token);
    questions.value = resp?.data ?? [];
    */
    //récupérer le nombre total de questions
    const info = await quizApiService.getQuizInfo();
    totalQuestions.value = info?.data?.size ?? 0;
    if (!totalQuestions.value || totalQuestions.value <= 0) {
      questions.value = [];
      return;
    }

    //Créer les requêtes parallèles car ça les fait parallèlement et plus vite et pas une fois pour chaque requête accumulée
    const requests = [];
    for (let pos = 1; pos <= totalQuestions.value; pos++) {
      requests.push(quizApiService.getQuestionByPosition(pos)); //Sans Await, du coup on reçois des promises à la place des réponses
    }
    //Envoi des requêtes en parallèle
    const settled = await Promise.allSettled(requests); // On attend que toutes les promesses soient réglées
    const loadedQuestions = [];
    for (const result of settled) {
      if (result.status === 'fulfilled' && result.value?.data) {
        loadedQuestions.push(result.value.data);
      }
    }

    loadedQuestions.sort((a, b) => (a.position ?? 0) - (b.position ?? 0));
    questions.value = loadedQuestions;
  } catch (e) {
    console.error(e);
    errorMsg.value = 'Impossible de charger les questions boss.';
  } finally {
    loading.value = false;
  }
}

function goCreate() {
  router.push('/admin/questions/new'); // route dédiée à la création (page à faire plus tard)
}
</script>

<template>
  <AdminHeader />
  <div class="container questions-list-container">
    <div class="header">
      <h1>
        Questions <small v-if="totalQuestions">({{ totalQuestions }})</small>
      </h1>
      <button @click="goCreate">Créer une question</button>
    </div>

    <div v-if="loading" class="loading">Chargement…</div>
    <p v-if="errorMsg" class="error-msg">{{ errorMsg }}</p>

    <ul v-if="!loading && !errorMsg" class="questions-list">
      <li v-for="q in questions" :key="q.id" class="question-item">
        <div>
          <strong>#{{ q.position }}</strong> — {{ q.title }}
        </div>
        <RouterLink class="view-link" :to="`/admin/questions/${q.id}/view`"> Voir </RouterLink>
      </li>
    </ul>
  </div>
</template>

<style scoped>
.questions-list-container {
  padding: 20px;
  max-width: 900px;
  margin: auto;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

h1 {
  font-family: 'Creepster', cursive;
  color: #9b59b6;
  margin: 0;
}

small {
  color: #ccc;
}

button {
  background-color: #9b59b6;
  color: white;
  border: none;
  padding: 10px 15px;
  font-family: 'Creepster', cursive;
  font-size: 1.2em;
  cursor: pointer;
  transition: background-color 0.3s;
}

button:hover {
  background-color: #8e44ad;
}

.loading,
.error-msg {
  text-align: center;
  padding: 20px;
  font-size: 1.2em;
}

.error-msg {
  color: #e74c3c;
}

.questions-list {
  list-style: none;
  padding: 0;
}

.question-item {
  background-color: #333;
  border: 1px solid #9b59b6;
  padding: 15px;
  margin-bottom: 10px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-radius: 5px;
}

.question-item div {
  color: #ecf0f1;
}

.view-link {
  color: #9b59b6;
  text-decoration: none;
  border: 1px solid #9b59b6;
  padding: 5px 10px;
  border-radius: 5px;
  transition:
    background-color 0.3s,
    color 0.3s;
}

.view-link:hover {
  background-color: #9b59b6;
  color: white;
}
</style>
