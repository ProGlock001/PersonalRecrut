import torch
import torch.nn as nn
import torchvision.models as models
from torchvision import transforms
import numpy as np
from PIL import Image
import cv2
import os
import random

class OCEANPersonalityModel(nn.Module):
    def __init__(self, num_classes=5):
        super(OCEANPersonalityModel, self).__init__()
        
        # Используем предобученный ResNet для извлечения фич из изображений
        self.cnn_backbone = models.resnet50(pretrained=True)
        num_features = self.cnn_backbone.fc.in_features
        self.cnn_backbone.fc = nn.Identity()  # Убираем классификатор
        
        # Замораживаем начальные слои
        for param in list(self.cnn_backbone.parameters())[:-50]:
            param.requires_grad = False
            
        # Модуль для временных особенностей (если несколько кадров)
        self.temporal_attention = nn.MultiheadAttention(
            embed_dim=num_features, 
            num_heads=8,
            dropout=0.1
        )
        
        # Модуль для анализа OCEAN черт
        self.ocean_analyzer = nn.Sequential(
            nn.Linear(num_features, 512),
            nn.BatchNorm1d(512),
            nn.ReLU(),
            nn.Dropout(0.3),
            
            nn.Linear(512, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(),
            nn.Dropout(0.3),
            
            nn.Linear(256, 128),
            nn.ReLU(),
            nn.Dropout(0.2),
            
            nn.Linear(128, num_classes),
            nn.Sigmoid()  # Выходы в диапазоне [0,1]
        )
        
    def forward(self, x):
        # x shape: (batch_size, channels, height, width)
        batch_size = x.shape[0]
        
        # Извлекаем фичи с помощью CNN
        features = self.cnn_backbone(x)  # (batch_size, num_features)
        
        # Анализ OCEAN черт
        ocean_scores = self.ocean_analyzer(features)
        
        return ocean_scores

class VideoPersonalityAnalyzer:
    def __init__(self):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        print(f"Using device: {self.device}")
        
        # Создаем и загружаем модель
        self.model = OCEANPersonalityModel()
        self.model.to(self.device)
        self.model.eval()
        
        # Трансформации для изображений
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406], 
                std=[0.229, 0.224, 0.225]
            )
        ])
        
        # Словарь для интерпретации OCEAN scores
        self.ocean_traits = {
            'openness': {
                'low': "Консервативный, традиционный, практичный",
                'high': "Креативный, любознательный, оригинальный"
            },
            'conscientiousness': {
                'low': "Спонтанный, гибкий, неорганизованный", 
                'high': "Организованный, ответственный, дисциплинированный"
            },
            'extraversion': {
                'low': "Сосредоточенный, независимый, сдержанный",
                'high': "Общительный, энергичный, уверенный"
            },
            'agreeableness': {
                'low': "Прямолинейный, конкурентный, скептичный",
                'high': "Добрый, отзывчивый, сотрудничающий"
            },
            'neuroticism': {
                'low': "Стабильный, спокойный, устойчивый",
                'high': "Чувствительный, эмоциональный, тревожный"
            }
        }
    
    def extract_frames(self, video_path, num_frames=10):
        """Извлекает ключевые кадры из видео"""
        try:
            frames = []
            cap = cv2.VideoCapture(video_path)
            
            if not cap.isOpened():
                print("Не удалось открыть видео файл")
                return frames
            
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            duration = total_frames / fps if fps > 0 else 0
            
            print(f"Видео: {total_frames} кадров, {fps:.1f} FPS, {duration:.1f} сек")
            
            # Выбираем кадры равномерно по времени
            frame_indices = np.linspace(0, total_frames - 1, num_frames, dtype=int)
            
            for idx in frame_indices:
                cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
                ret, frame = cap.read()
                
                if ret and frame is not None:
                    try:
                        # Конвертируем BGR в RGB
                        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                        pil_image = Image.fromarray(frame_rgb)
                        frames.append(pil_image)
                    except Exception as e:
                        print(f"Ошибка обработки кадра {idx}: {e}")
                        continue
            
            cap.release()
            
            if not frames:
                print("Не удалось извлечь ни одного кадра")
                # Создаем тестовый кадр
                test_frame = Image.new('RGB', (224, 224), color='gray')
                frames.append(test_frame)
            
            print(f"Успешно извлечено {len(frames)} кадров")
            return frames
            
        except Exception as e:
            print(f"Ошибка при извлечении кадров: {e}")
            # Возвращаем тестовый кадр в случае ошибки
            test_frame = Image.new('RGB', (224, 224), color='gray')
            return [test_frame]
    
    def analyze_frame_features(self, frame):
        """Анализирует визуальные особенности кадра"""
        try:
            # Конвертируем в numpy для анализа
            img_array = np.array(frame)
            
            # Анализ яркости (может указывать на экстраверсию)
            brightness = np.mean(img_array) / 255.0
            
            # Анализ цветового разнообразия (может указывать на открытость)
            colors_std = np.std(img_array, axis=(0, 1))
            color_variety = np.mean(colors_std) / 255.0
            
            # Анализ контрастности
            contrast = np.std(img_array) / 255.0
            
            return {
                'brightness': float(brightness),
                'color_variety': float(color_variety),
                'contrast': float(contrast)
            }
            
        except Exception as e:
            print(f"Ошибка анализа кадра: {e}")
            return {
                'brightness': 0.5,
                'color_variety': 0.5, 
                'contrast': 0.5
            }
    
    def predict_ocean_from_video(self, video_path):
        """Основной метод для предсказания OCEAN черт из видео"""
        try:
            print("Начало анализа видео...")
            
            # Извлекаем кадры
            frames = self.extract_frames(video_path, num_frames=5)
            
            if not frames:
                return self.get_default_scores()
            
            # Анализируем особенности первого кадра
            frame_features = self.analyze_frame_features(frames[0])
            
            # Преобразуем первый кадр для модели
            input_tensor = self.transform(frames[0]).unsqueeze(0).to(self.device)
            
            print("Выполняем предсказание OCEAN черт...")
            
            # Предсказание моделью
            with torch.no_grad():
                ocean_scores = self.model(input_tensor)
            
            raw_scores = ocean_scores.cpu().numpy()[0]
            
            # Корректируем scores на основе визуальных особенностей
            adjusted_scores = self.adjust_scores_with_features(raw_scores, frame_features)
            
            # Интерпретируем результаты
            interpretation = self.interpret_ocean_scores(adjusted_scores)
            
            print("Анализ завершен!")
            for trait, score in adjusted_scores.items():
                print(f"{trait}: {score:.3f} - {interpretation[trait]['level']}")
            
            return {
                'scores': adjusted_scores,
                'interpretation': interpretation,
                'frame_analysis': frame_features,
                'frames_analyzed': len(frames)
            }
            
        except Exception as e:
            print(f"Ошибка при анализе видео: {e}")
            return self.get_default_analysis()
    
    def adjust_scores_with_features(self, raw_scores, frame_features):
        """Корректирует scores на основе визуальных особенностей"""
        scores_dict = {
            'openness': float(raw_scores[0]),
            'conscientiousness': float(raw_scores[1]),
            'extraversion': float(raw_scores[2]),
            'agreeableness': float(raw_scores[3]),
            'neuroticism': float(raw_scores[4])
        }
        
        # Эвристические корректировки на основе визуальных особенностей
        brightness = frame_features['brightness']
        color_variety = frame_features['color_variety']
        contrast = frame_features['contrast']
        
        # Яркость может влиять на экстраверсию
        scores_dict['extraversion'] = np.clip(scores_dict['extraversion'] + (brightness - 0.5) * 0.2, 0, 1)
        
        # Цветовое разнообразие может влиять на открытость
        scores_dict['openness'] = np.clip(scores_dict['openness'] + (color_variety - 0.5) * 0.3, 0, 1)
        
        # Контрастность может влиять на добросовестность
        scores_dict['conscientiousness'] = np.clip(scores_dict['conscientiousness'] + (contrast - 0.5) * 0.1, 0, 1)
        
        return scores_dict
    
    def interpret_ocean_scores(self, scores):
        """Интерпретирует числовые scores в текстовое описание"""
        interpretation = {}
        
        for trait, score in scores.items():
            level = "высокий" if score > 0.7 else "средний" if score > 0.3 else "низкий"
            description = self.ocean_traits[trait]['high' if score > 0.5 else 'low']
            
            interpretation[trait] = {
                'score': score,
                'level': level,
                'description': description,
                'display_score': f"{score:.1%}"
            }
        
        return interpretation
    
    def get_default_scores(self):
        """Возвращает scores по умолчанию"""
        return {
            'openness': 0.5,
            'conscientiousness': 0.5,
            'extraversion': 0.5,
            'agreeableness': 0.5,
            'neuroticism': 0.5
        }
    
    def get_default_analysis(self):
        """Возвращает полный анализ по умолчанию"""
        default_scores = self.get_default_scores()
        return {
            'scores': default_scores,
            'interpretation': self.interpret_ocean_scores(default_scores),
            'frame_analysis': {
                'brightness': 0.5,
                'color_variety': 0.5,
                'contrast': 0.5
            },
            'frames_analyzed': 0
        }

# Утилита для тестирования
def test_video_analysis():
    """Тестирует работу анализатора"""
    print("Тестирование Video Personality Analyzer...")
    
    analyzer = VideoPersonalityAnalyzer()
    
    # Создаем тестовое изображение
    test_image = Image.new('RGB', (224, 224), color=(100, 150, 200))
    test_path = "test_frame.jpg"
    test_image.save(test_path)
    
    # Тестируем анализ кадра
    frame_features = analyzer.analyze_frame_features(test_image)
    print("Анализ кадра:", frame_features)
    
    # Тестируем предсказание
    test_input = analyzer.transform(test_image).unsqueeze(0).to(analyzer.device)
    with torch.no_grad():
        output = analyzer.model(test_input)
        print("Тестовое предсказание:", output.cpu().numpy())
    
    # Удаляем тестовый файл
    if os.path.exists(test_path):
        os.remove(test_path)
    
    print("Тестирование завершено!")

if __name__ == "__main__":
    test_video_analysis()