<script setup>
import { onMounted, ref, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import quizApiService from '@/services/QuizApiService';
import AdminHeader from '@/components/AdminHeader.vue';

const route = useRoute();
const router = useRouter();

const id = computed(() => route.params.id);
const loading = ref(false);
const errorMsg = ref('');
const question = ref(null);

onMounted(async () => {
  const token = localStorage.getItem('token');
  if (!token) {
    router.push('/login');
    return;
  }
  await loadQuestion();
});

async function loadQuestion() {
  loading.value = true;
  errorMsg.value = '';
  try {
    const token = localStorage.getItem('token');
    const resp = await quizApiService.getQuestionById(id.value);
    question.value = resp?.data ?? null;
    if (!question.value) throw new Error('Question introuvable');
  } catch (e) {
    console.error(e);
    errorMsg.value = 'Impossible de charger la question.';
  } finally {
    loading.value = false;
  }
}

function editQuestion() {
  router.push(`/admin/questions/${id.value}/edit`);
}

async function deleteQuestion() {
  if (!confirm('Supprimer cette question ?')) return;
  try {
    const token = localStorage.getItem('token');
    await quizApiService.deleteQuestionById(id.value, token);
    router.push('/admin/questions');
  } catch (e) {
    console.error(e);
    errorMsg.value = 'Erreur lors de la suppression.';
  }
}
</script>

<template>
  <AdminHeader />
  <div class="container" style="max-width: 900px">
    <h2 class="my-4">Détail de la question</h2>

    <div v-if="loading">Chargement…</div>
    <p v-if="errorMsg" class="text-danger">{{ errorMsg }}</p>

    <div v-if="!loading && question">
      <div class="d-flex justify-content-end mb-3">
        <button class="btn btn-primary me-2" @click="editQuestion">Éditer</button>
        <button class="btn btn-danger" @click="deleteQuestion">Supprimer</button>
      </div>

      <h4 class="mb-1">#{{ question.position }} — {{ question.title }}</h4>
      <p class="text-muted">{{ question.text }}</p>

      <div v-if="question.image" class="mb-3">
        <img
          :src="question.image"
          class="img-fluid rounded"
          style="max-height: 240px"
          alt="image"
        />
      </div>

      <h5 class="mt-3">Réponses</h5>
      <ul class="list-group">
        <li
          v-for="(a, i) in question.possibleAnswers"
          :key="i"
          class="list-group-item d-flex align-items-center justify-content-between"
        >
          <span>{{ a.text }}</span>
          <span v-if="a.isCorrect" class="badge bg-success">Correcte</span>
        </li>
      </ul>
    </div>
  </div>
</template>
