<script setup>
import { onMounted, reactive, ref, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import quizApiService from '@/services/QuizApiService';
import ImageUpload from '@/components/ImageUpload.vue';
import AdminHeader from '@/components/AdminHeader.vue';

const route = useRoute();
const router = useRouter();

// Mode automatique selon la route : new => create, sinon edit
const isCreate = computed(() => route.path.endsWith('/new'));
const questionId = computed(() => route.params.id);

// --- Formulaire réactif ---
const form = reactive({
  position: 1,
  title: '',
  text: '',
  image: '',
  answers: [
    { text: '', isCorrect: false },
    { text: '', isCorrect: false },
    { text: '', isCorrect: false },
    { text: '', isCorrect: false },
  ],
});

const loading = ref(false);
const errorMsg = ref('');

// --- Chargement si on est en mode edit ---
async function loadQuestion() {
  if (isCreate.value) return;
  loading.value = true;
  try {
    const token = localStorage.getItem('token');
    if (!token) {
      router.push('/login');
      return;
    }

    //const resp = await quizApiService.call('get', `/questions/${questionId.value}`, null, token);
    const resp = await quizApiService.getQuestionById(questionId.value);
    const q = resp?.data;
    if (!q) throw new Error('Question introuvable');

    // Clone dans form (pas de props ici, mais on copie quand même proprement)
    form.position = q.position ?? 1;
    form.title = q.title ?? '';
    form.text = q.text ?? '';
    form.image = q.image ?? '';
    // Forçage pour avoir 4 réponses
    const arr = (q.possibleAnswers ?? []).slice(0, 4);
    while (arr.length < 4) arr.push({ text: '', isCorrect: false });
    form.answers = arr;
  } catch (e) {
    console.error(e);
    errorMsg.value = 'Impossible de charger la question.';
  } finally {
    loading.value = false;
  }
}

function imageFileChangedHandler(b64String) {
  form.image = b64String || '';
}

function toggleCorrect(idx) {
  form.answers.forEach((a, i) => {
    a.isCorrect = i === idx ? !a.isCorrect : false;
  });
}

// --- Validation minimale ---
function validate() {
  if (!Number.isInteger(Number(form.position)) || Number(form.position) < 1)
    return 'Position invalide.';
  if (!form.title.trim()) return 'Titre requis.';
  if (!form.text.trim()) return 'Intitulé requis.';
  if (form.answers.length !== 4) return 'Il faut exactement 4 réponses.';
  if (form.answers.some((a) => !a.text.trim())) return 'Chaque réponse doit avoir un intitulé.';
  if (!form.answers.some((a) => a.isCorrect)) return 'Choisissez la réponse correcte.';
  return null;
}

// --- Sauvegarde (POST si create, PUT si edit) ---
async function save() {
  const err = validate();
  if (err) {
    errorMsg.value = err;
    return;
  }

  const token = localStorage.getItem('token');
  if (!token) {
    router.push('/login');
    return;
  }

  const payload = {
    position: Number(form.position),
    title: form.title.trim(),
    text: form.text.trim(),
    image: form.image || null,
    possibleAnswers: form.answers.map((a) => ({
      text: a.text.trim(),
      isCorrect: !!a.isCorrect,
    })),
  };

  try {
    if (isCreate.value) {
      await quizApiService.postQuestions(payload, token);
    } else {
      await quizApiService.updateQuestionById(questionId.value, payload, token);
    }
    router.push('/admin/questions');
  } catch (e) {
    console.error(e);
    errorMsg.value = `Erreur lors de la sauvegarde`;
  }
}

function cancel() {
  router.push('/admin/questions');
}

onMounted(async () => {
  const token = localStorage.getItem('token');
  if (!token) {
    router.push('/login');
    return;
  }
  await loadQuestion();
});
</script>

<template>
  <AdminHeader />
  <div class="container" style="max-width: 720px">
    <h2 class="my-4">{{ isCreate ? 'Créer une question' : 'Éditer la question' }}</h2>

    <div v-if="loading">Chargement…</div>
    <div v-else>
      <div class="mb-3">
        <label class="form-label">Position</label>
        <input type="number" class="form-control" v-model="form.position" min="1" />
      </div>

      <div class="mb-3">
        <label class="form-label">Titre</label>
        <input
          type="text"
          class="form-control"
          v-model="form.title"
          placeholder="Titre de la question"
        />
      </div>

      <div class="mb-3">
        <label class="form-label">Intitulé</label>
        <textarea
          class="form-control"
          rows="3"
          v-model="form.text"
          placeholder="Énoncé de la question"
        ></textarea>
      </div>

      <div class="mb-3">
        <label class="form-label">Image (optionnel)</label>
        <ImageUpload @file-change="imageFileChangedHandler" :fileDataUrl="form.image" />
        <div v-if="form.image" class="mt-2">
          <img :src="form.image" class="img-fluid rounded" style="max-height: 200px" alt="aperçu" />
        </div>
      </div>

      <div class="mb-2">
        <label class="form-label">Réponses (4 exactement)</label>
      </div>

      <div v-for="(a, i) in form.answers" :key="i" class="border rounded p-2 mb-2">
        <div class="d-flex align-items-center">
          <input
            class="form-check-input me-2"
            type="checkbox"
            :checked="a.isCorrect"
            @change="toggleCorrect(i)"
            :id="`ans-${i}`"
          />
          <label class="form-label me-2 m-0" :for="`ans-${i}`">Correcte</label>

          <input
            type="text"
            class="form-control"
            v-model="a.text"
            :placeholder="`Réponse #${i + 1}`"
          />
        </div>
      </div>

      <p v-if="errorMsg" class="text-danger">{{ errorMsg }}</p>

      <div class="d-flex justify-content-end mt-3">
        <button class="btn btn-secondary me-2" @click="cancel">Annuler</button>
        <button class="btn btn-success" @click="save">Sauvegarder</button>
      </div>
    </div>
  </div>
</template>
