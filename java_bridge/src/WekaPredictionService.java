import java.io.BufferedReader;
import java.io.FileReader;
import java.io.InputStreamReader;
import java.io.PrintWriter;
import java.nio.charset.StandardCharsets;
import java.util.Locale;

import weka.classifiers.Classifier;
import weka.core.DenseInstance;
import weka.core.Instance;
import weka.core.Instances;
import weka.core.SerializationHelper;

public class WekaPredictionService {
    public static void main(String[] args) throws Exception {
        if (args.length != 2) {
            System.err.println("Uso: WekaPredictionService <modelo.model> <estructura.arff>");
            System.exit(2);
        }

        Classifier classifier = (Classifier) SerializationHelper.read(args[0]);
        Instances structure;
        try (BufferedReader reader = new BufferedReader(new FileReader(args[1], StandardCharsets.UTF_8))) {
            structure = new Instances(reader);
        }
        structure.setClassIndex(structure.numAttributes() - 1);

        PrintWriter output = new PrintWriter(System.out, true, StandardCharsets.UTF_8);
        BufferedReader input = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
        output.println("READY");

        String line;
        while ((line = input.readLine()) != null) {
            if (line.isBlank()) {
                continue;
            }
            try {
                String[] values = line.split("\\|", -1);
                if (values.length != 7) {
                    throw new IllegalArgumentException("Se esperaban siete atributos.");
                }

                Instance instance = new DenseInstance(structure.numAttributes());
                instance.setDataset(structure);
                instance.setValue(0, Double.parseDouble(values[0]));
                instance.setValue(1, Double.parseDouble(values[1]));
                instance.setValue(2, Double.parseDouble(values[2]));
                instance.setValue(3, Double.parseDouble(values[3]));
                instance.setValue(4, Double.parseDouble(values[4]));
                instance.setValue(5, Double.parseDouble(values[5]));
                instance.setValue(6, values[6]);
                instance.setMissing(structure.classIndex());

                double classIndex = classifier.classifyInstance(instance);
                double[] distribution = classifier.distributionForInstance(instance);
                String className = structure.classAttribute().value((int) classIndex);
                output.printf(
                    Locale.US,
                    "%s\t%.10f\t%.10f\t%.10f%n",
                    className,
                    distribution[0],
                    distribution[1],
                    distribution[2]
                );
            } catch (Exception error) {
                String message = error.getMessage() == null ? error.getClass().getSimpleName() : error.getMessage();
                output.println("ERROR\t" + message.replace('\t', ' '));
            }
        }
    }
}
