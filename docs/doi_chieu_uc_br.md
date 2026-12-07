# Đối chiếu Use Case, Business Rule, Design Pattern với mã nguồn

Tài liệu này dùng khi viết báo cáo (Chương 4–7) và khi điền cột "Minh chứng" của checklist.
Đường dẫn tính từ `src/clusterlab/`.

## 1. Use Case → phương thức điều khiển

| UC | Chức năng | Phương thức | Lớp thực hiện chính |
|---|---|---|---|
| UC01 | Nhập CSV/JSON | `DataController.import_data` | `ImporterRegistry`, `CSVImporter`, `JSONImporter`, `TSVImporter`, `CSVReader`, `JSONReader` |
| UC02 | Chỉnh sửa, Undo/Redo | `DataController.add_row`, `update_cell`, `delete_row`, `edit_data`, `undo`, `redo` | `AddRowCommand`, `UpdateCellCommand`, `DeleteRowCommand`, `CommandHistory`, `Dataset` |
| UC03 | Kiểm tra và làm sạch | `DataController.clean_data` | `DataCleaner`, `CleaningOptions`, `CleaningReport` |
| UC04 | Chọn đặc trưng | `DataController.select_features` | `FeatureSelector`, `FeatureSelection` |
| UC05 | Chuẩn hóa | `DataController.normalize` | `DataPreprocessor`, `ZScoreScaler`, `MinMaxScaler`, `RobustScaler`, `NoScaler` |
| UC06 | Lưu và xuất | `DataController.export_result` | `ResultExporter`, `CSVResultWriter`, `JSONResultWriter`, `ExportRequest` |
| UC07 | Cấu hình K-Means | `ClusteringController.configure` | `KMeansConfig` |
| UC08 | Phân cụm | `ClusteringController.run` | `KMeansEngine`, các `CentroidInitializer` |
| UC09 | Mô phỏng hội tụ | `ClusteringController.get_iteration` | `IterationSnapshot`, `IterationObserver` |
| UC10 | Gợi ý số cụm | `ClusteringController.suggest_k` | `ElbowAnalyzer` |
| UC11 | Đánh giá | `ClusteringController.evaluate` | `ClusterEvaluator` |
| UC12 | So sánh thực nghiệm | `ClusteringController.compare` | `ExperimentRunner` |

## 2. Business Rule → nơi cài đặt → test

| BR | Nơi cài đặt | Test |
|---|---|---|
| BR01 | `CSVReader._check_header`, `JSONReader.read` | `test_csv_bad_header_rejected`, `test_json_invalid_rejected` |
| BR02 | `DatasetImporter.import_dataset`, `DataCleaner.clean`, `validation.validate_matrix` | `test_csv_empty_rejected`, `test_clean_fails_when_nothing_left` |
| BR03 | `FeatureSelector.select`, `DataCleaner.clean`, `validation.validate_matrix` | `test_feature_selection_rules`, `test_non_finite_data_rejected` |
| BR04 | `DataCleaner.clean` (bỏ dòng / điền trung bình / trung vị) | `test_clean_drop_rows`, `test_clean_fill_mean_and_median` |
| BR05 | `CommandHistory.execute` xóa ngăn Redo | `test_new_command_after_undo_clears_redo` |
| BR06 | `FeatureSelection.__post_init__`, `FeatureSelector.select` | `test_feature_selection_rules` |
| BR07 | `Scaler.fit`, `ScalingParameters.transform` | `test_constant_column_scaled_to_zero_and_inverse_exact` |
| BR08 | `Dataset.version`, `DataController.is_stale`, `ClusteringController.invalidate`, `ResultExporter.export` | `test_editing_data_invalidates_current_result_but_keeps_history`, `test_csv_export_matches_row_ids_and_original_values`, `test_export_rejects_mismatched_run` |
| BR09 | `KMeansConfig`, `validation.validate_k` | `test_config_rejects_invalid_values`, `test_k_larger_than_distinct_vectors_rejected` |
| BR10 | `KMeansConfig.__post_init__` | `test_config_rejects_invalid_values` |
| BR11 | `KMeansConfig.__post_init__`, `KMeansEngine.fit` | `test_config_rejects_invalid_values`, `test_unregistered_init_method_rejected` |
| BR12 | `KMeansEngine.assign_labels` | `test_tie_goes_to_lower_index` |
| BR13 | `KMeansEngine.update_centroids` | `test_six_points_wcss_is_16_over_3`, `test_k_one_gives_global_mean` |
| BR14 | `KMeansEngine.handle_empty_clusters` | `test_handle_empty_cluster_moves_farthest_point`, `test_empty_cluster_during_run_is_recovered` |
| BR15 | `ClusterEvaluator.compute_silhouette` | `test_silhouette_not_defined_cases`, `test_evaluate_k1_gives_na` |
| BR16 | `ExperimentRunner.run`, `ElbowAnalyzer.analyze` | `test_compare_init_methods` |

## 3. Design Pattern

| Mẫu | Phụ trách | Vai trò trong code |
|---|---|---|
| Strategy | Chung | Strategy: `CentroidInitializer`; ConcreteStrategy: `RandomInitializer`, `KMeansPlusPlusInitializer`, `MaximinInitializer`; Context: `KMeansEngine` |
| Observer | Chung | Subject: `KMeansEngine` (`subscribe`, `unsubscribe`, `_notify`); Observer: `IterationObserver`; ConcreteObserver: `SignalObserver` (GUI), observer trong test |
| Factory Method | Duy | Creator: `DatasetImporter.import_dataset` gọi factory method `create_reader()`; ConcreteCreator: `CSVImporter`, `TSVImporter`, `JSONImporter`; Product: `DatasetReader`; ConcreteProduct: `CSVReader`, `TSVReader`, `JSONReader` |
| Command | Duy | Command: `Command`; ConcreteCommand: `AddRowCommand`, `UpdateCellCommand`, `DeleteRowCommand`; Receiver: `Dataset`; Invoker: `CommandHistory`; Client: `DataController` |

Mở rộng ngay trên code (checklist mục 12):

- Chung: thêm `MaximinInitializer` chỉ bằng một lớp mới và một dòng đăng ký, không sửa `KMeansEngine` (`test_strategy_can_be_replaced`, `test_maximin_picks_farthest_point`).
- Duy: thêm `TSVReader`/`TSVImporter` kế thừa CSV; đăng ký định dạng mới trong test `test_new_format_can_be_registered`. Thêm `RobustScaler` kế thừa `Scaler`.

## 4. Lớp thực thể dùng chung (`shared/models`)

Dữ liệu: `Dataset`, `DataRow`, `Feature`, `FeatureSelection`, `CleaningOptions`, `CleaningReport`, `ScalingOptions`, `ScalingParameters`, `PreparedDataset`, `ExportRequest`.
Phân cụm: `KMeansConfig`, `Centroid`, `Cluster`, `ClusterAssignment`, `IterationSnapshot`, `ClusteringResult`.
Đánh giá: `EvaluationResult`, `ElbowPoint`, `ElbowResult`, `ExperimentResult`.
Khác: `AppConfig`, các enum `FeatureType`, `MissingValueStrategy`, `ScalingMethod`, `ExportFormat`, `StopReason`.

## 5. Interface ghép nối hai phân hệ

`CentroidInitializer`, `IterationObserver`, `DatasetReader`, `ResultRepository` (trong `shared/interfaces`), cùng `PreparedDataset` là hợp đồng dữ liệu giữa `DataController` và `ClusteringController`. Hai controller được ghép trong `main.py`: `DataController.add_change_listener` gọi `ClusteringController.invalidate` khi dữ liệu gốc thay đổi.
