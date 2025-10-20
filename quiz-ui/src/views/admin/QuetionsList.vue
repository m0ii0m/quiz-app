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
  <div class="container" style="max-width: 900px">
    <div class="d-flex justify-content-between align-items-center my-4">
      <h1 class="m-0">
        Questions <small v-if="totalQuestions" class="text-muted">({{ totalQuestions }})</small>
      </h1>
      <!-- Bouton “Créer une question” -->
      <button class="btn btn-success" @click="goCreate">Créer une question</button>
    </div>

    <div v-if="loading">Chargement…</div>
    <p v-if="errorMsg" class="text-danger">{{ errorMsg }}</p>

    <!-- Liste cliquable des questions -->
    <ul v-if="!loading && !errorMsg" class="list-group">
      <li
        v-for="q in questions"
        :key="q.id"
        class="list-group-item d-flex justify-content-between align-items-center"
      >
        <div>
          <strong>#{{ q.position }}</strong> — {{ q.title }}
        </div>
        <!-- Chaque item cliquable pointe vers la page de détail -->
        <RouterLink class="btn btn-sm btn-outline-primary" :to="`/admin/questions/${q.id}/view`">
          Voir
        </RouterLink>
      </li>
    </ul>
  </div>
</template>
