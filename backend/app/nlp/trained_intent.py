# import torch
# from transformers import AutoTokenizer, AutoModelForSequenceClassification, Trainer, TrainingArguments
# from torch.utils.data import Dataset
# import os
#
#
# class IntentDataset(Dataset):
#     def __init__(self, texts, labels, tokenizer):
#         self.encodings = tokenizer(texts, truncation=True, padding=True, max_length=128)
#         self.labels = labels
#
#     def __len__(self):
#         return len(self.labels)
#
#     def __getitem__(self, idx):
#         item = {key: torch.tensor(val[idx]) for key, val in self.encodings.items()}
#         item['labels'] = torch.tensor(self.labels[idx])
#         return item
#
#
# texts = [
#     "Tranzaksiya yaratish", "Pul o'tkazish", "To'lov qilish", "Yangi to'lov",
#     "Создать транзакцию", "Сделать платеж", "Перевести деньги", "Новый платеж",
#     "Create transaction", "Make payment", "Transfer money", "New payment",
#     "INN 305123456 ga to'lov", "12500000 so'm yuborish", "Yangi tranzaksiya kerak",
#     "Платеж на сумму 1000000", "Transfer 5000000 UZS", "Payment to INN 305123456",
#     "Pul jo'natish kerak", "Оплата услуг",
#
#     "Ro'yxatni ko'rsat", "Tranzaksiyalar ro'yxati", "Barcha to'lovlar", "Ko'rsatish",
#     "Список транзакций", "Показать платежи", "Все транзакции", "Посмотреть",
#     "List transactions", "Show payments", "View transactions", "Display list",
#     "So'nggi tranzaksiyalar", "Oxirgi to'lovlar", "Barcha o'tkazmalar",
#     "Последние платежи", "История транзакций", "Мои переводы",
#     "Recent transactions", "Transaction history", "My payments",
#
#     "Yuborish", "Jo'natish", "Tasdiqlash", "Tranzaksiyani yuborish",
#     "Отправить", "Подтвердить", "Выполнить", "Отправить транзакцию",
#     "Send", "Submit", "Confirm", "Execute transaction",
#     "ID 5 ni yuborish", "Tranzaksiya 10 ni tasdiqlash", "Jo'natish kerak",
#     "Отправить платеж 3", "Подтвердить транзакцию 7", "Execute payment 9",
#     "Submit transaction 2", "Confirm payment",
#
#     "Yordam", "Yordam bering", "Qanday ishlaydi", "Ko'mak kerak",
#     "Помощь", "Помогите", "Как работает", "Нужна помощь",
#     "Help", "Help me", "How to use", "Need help",
#     "Nima qilish mumkin", "Qanday buyruqlar bor", "Tushunmadim",
#     "Что можно делать", "Какие команды есть", "Не понял",
#     "What can I do", "Available commands", "I don't understand",
# ]
#
# labels = [0] * 20 + [1] * 20 + [2] * 20 + [3] * 20
#
# torch.set_num_threads(4)
# model_path = "./models/minilm-v6"
#
# print("Loading MiniLM-v6 base model...")
# tokenizer = AutoTokenizer.from_pretrained(model_path)
# model = AutoModelForSequenceClassification.from_pretrained(
#     model_path,
#     num_labels=4,
#     ignore_mismatched_sizes=True
# )
#
# dataset = IntentDataset(texts, labels, tokenizer)
#
# training_args = TrainingArguments(
#     output_dir="./models/minilm-intent-trained",
#     num_train_epochs=25,
#     per_device_train_batch_size=8,
#     learning_rate=3e-5,
#     save_strategy="epoch",
#     no_cuda=True,
#     logging_steps=5,
#     save_total_limit=2,
# )
#
#
# trainer = Trainer(
#     model=model,
#     args=training_args,
#     train_dataset=dataset,
# )
#
# trainer.train()
#
#
# output_path = "./models/minilm-intent-trained"
# model.save_pretrained(output_path)
# tokenizer.save_pretrained(output_path)


from minillm import MiniLLM

model = MiniLLM.from_pretrained("MiniLLM-v6", local_files_only=True)
tokenizer = model.get_tokenizer()

