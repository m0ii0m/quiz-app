<script setup>
defineProps({
  scores: {
    type: Array,
    required: true,
  },
  currentPlayerName: {
    type: String,
    default: '',
  },
});
</script>

<template>
  <div class="participations-section">
    <h3>Historique des participations :</h3>
    <ul>
      <li
        v-for="(scoreEntry, index) in scores"
        v-bind:key="scoreEntry.playerName"
        :style="{
          color: scoreEntry.playerName === currentPlayerName ? 'red' : 'white',
        }"
      >
        {{ index + 1 }}. {{ scoreEntry.playerName }} - {{ scoreEntry.score }}
      </li>
    </ul>
  </div>
</template>

<style scoped>
ul {
  list-style-type: none;
  padding: 0;
}
</style>
