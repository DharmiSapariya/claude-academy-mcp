const element = id => document.getElementById(id);
const predictions = new Map();
let current = 0;

function showReply() {
  const stop = sessionLog[current];
  const choice = predictions.get(current);
  element("reply").hidden = choice === undefined;
  if (choice === undefined) return;
  element("verdict").textContent = choice === stop.answer
    ? "You called it." : "The server says otherwise. Answer — " + stop.choices[stop.answer];
  element("note").textContent = stop.note;
  element("result").textContent = JSON.stringify(stop.result, null, 2);
  element("next").textContent = current + 1 === sessionLog.length ? "Replay from the start ↺" : "Next exchange →";
}

function select(index) {
  current = index;
  const stop = sessionLog[index];
  Array.from(element("index").children).forEach((button, i) => {
    button.setAttribute("aria-current", String(i === index));
  });
  element("counter").textContent = "RECORDED EXCHANGE  /  " + (index + 1) + " OF " + sessionLog.length;
  element("title").textContent = stop.title;
  element("request").textContent = stop.method + "\n" + JSON.stringify(stop.params, null, 2);
  element("question").textContent = stop.question;
  element("choices").replaceChildren();
  document.querySelector("details").open = false;
  stop.choices.forEach((label, i) => {
    const button = document.createElement("button");
    button.textContent = label;
    button.onclick = () => {
      predictions.set(index, i);
      showReply();
    };
    element("choices").append(button);
  });
  showReply();
}

sessionLog.forEach((stop, i) => {
  const button = document.createElement("button");
  button.textContent = (i + 1) + ". " + stop.title;
  button.onclick = () => select(i);
  element("index").append(button);
});
element("next").onclick = () => {
  if (current === sessionLog.length - 1) predictions.clear();
  select((current + 1) % sessionLog.length);
  element("choices").firstChild.focus();
};
select(0);
